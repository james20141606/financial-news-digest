from collections import defaultdict
from datetime import datetime
from typing import Dict, List

from jinja2 import Environment, FileSystemLoader, select_autoescape

from src.models.news_article import NewsArticle
from src.processors.classifier import NewsClassifier
from src.utils.config_loader import config
from src.utils.logger import logger


class EmailTemplateEngine:
    """Email template rendering engine."""

    def __init__(self, template_dir: str = 'templates'):
        """
        Initialize template engine.

        Args:
            template_dir: Path to template directory
        """
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )
        self.email_config = config.main_config.get('email', {})
        self.classifier = NewsClassifier()

    def render(self, articles: List[NewsArticle]) -> Dict[str, str]:
        """
        Render email from articles.

        Args:
            articles: List of articles to include

        Returns:
            Dictionary with 'html' and 'text' versions
        """
        # Group articles by category
        categories_data = self._group_by_category(articles)

        # Prepare template context
        context = {
            'date': datetime.now().strftime('%B %d, %Y'),
            'generation_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'categories': categories_data,
            'total_articles': len(articles),
            'total_categories': len(categories_data),
            'total_sources': len(set(a.source for a in articles)),
            'include_images': self.email_config.get('include_images', True),
        }

        # Render HTML version
        template = self.env.get_template('email_template.html')
        html_content = template.render(**context)

        # Generate plain text version
        text_content = self._render_text_version(articles, categories_data)

        logger.info(f"Rendered email with {len(articles)} articles")

        return {
            'html': html_content,
            'text': text_content,
        }

    def _group_by_category(self, articles: List[NewsArticle]) -> Dict[str, dict]:
        """
        Group articles by category.

        Args:
            articles: List of articles

        Returns:
            Dictionary mapping category names to article data
        """
        category_articles = defaultdict(list)

        # Group articles by their primary category
        for article in articles:
            # Get primary category (first one)
            primary_category = article.categories[0] if article.categories else 'corporate'
            category_articles[primary_category].append(article)

        # Sort articles within each category by score
        for category in category_articles:
            category_articles[category].sort(
                key=lambda x: x.importance_score,
                reverse=True
            )

        # Build category data with metadata
        categories_data = {}

        # Define category order
        category_order = ['stock', 'forex', 'commodity', 'macro', 'crypto', 'corporate']

        for category in category_order:
            if category in category_articles:
                categories_data[category] = {
                    'display_name': self.classifier.get_category_display_name(category),
                    'emoji': self.classifier.get_category_emoji(category),
                    'articles': self._prepare_articles_for_template(
                        category_articles[category]
                    ),
                }

        return categories_data

    def _prepare_articles_for_template(
        self,
        articles: List[NewsArticle]
    ) -> List[Dict]:
        """
        Prepare articles for template rendering.

        Args:
            articles: List of articles

        Returns:
            List of article dictionaries
        """
        max_summary_length = self.email_config.get('max_summary_length', 200)

        prepared = []

        for article in articles:
            # Truncate summary if needed
            summary = article.summary or article.content or ''
            if len(summary) > max_summary_length:
                summary = summary[:max_summary_length].rsplit(' ', 1)[0] + '...'

            # Format published date
            published_str = article.published_at.strftime('%Y-%m-%d %H:%M')

            prepared.append({
                'title': article.title,
                'url': article.url,
                'source': article.source,
                'author': article.author,
                'published_at': published_str,
                'summary': summary,
                'image_url': article.image_url,
                'region': article.region,
                'importance_score': article.importance_score,
            })

        return prepared

    def _render_text_version(
        self,
        articles: List[NewsArticle],
        categories_data: Dict[str, dict]
    ) -> str:
        """
        Render plain text version of email.

        Args:
            articles: List of articles
            categories_data: Grouped category data

        Returns:
            Plain text email content
        """
        lines = []

        # Header
        lines.append("=" * 80)
        lines.append("📰 DAILY FINANCIAL NEWS DIGEST")
        lines.append(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        lines.append("=" * 80)
        lines.append("")

        # Stats
        lines.append(f"Total Articles: {len(articles)}")
        lines.append(f"Categories: {len(categories_data)}")
        lines.append(f"Sources: {len(set(a.source for a in articles))}")
        lines.append("")
        lines.append("=" * 80)
        lines.append("")

        # Categories
        for category_name, category_data in categories_data.items():
            lines.append(f"\n{category_data['emoji']} {category_data['display_name']}")
            lines.append("-" * 80)

            for i, article in enumerate(category_data['articles'], 1):
                lines.append(f"\n{i}. {article['title']}")
                lines.append(f"   Source: {article['source']} | {article['published_at']}")
                if article['author']:
                    lines.append(f"   Author: {article['author']}")
                if article['summary']:
                    lines.append(f"   {article['summary']}")
                lines.append(f"   Read more: {article['url']}")

            lines.append("")

        # Footer
        lines.append("\n" + "=" * 80)
        lines.append("This is an automated daily digest of financial news.")
        lines.append(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 80)

        return "\n".join(lines)
