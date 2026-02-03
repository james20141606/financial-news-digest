from typing import Dict, List, Set

from src.models.news_article import NewsArticle
from src.utils.config_loader import config
from src.utils.logger import logger


class NewsClassifier:
    """Classify news articles into categories."""

    def __init__(self):
        """Initialize news classifier."""
        categories_config = config.categories_config
        self.categories = categories_config['categories']
        self.regions = categories_config['regions']

    def classify(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """
        Classify articles into categories.

        Args:
            articles: List of articles to classify

        Returns:
            Classified articles
        """
        for article in articles:
            # Classify by category
            article.categories = self._classify_categories(article)

            # Classify by region
            article.region = self._classify_region(article)

        logger.info(f"Classified {len(articles)} articles")
        return articles

    def _classify_categories(self, article: NewsArticle) -> List[str]:
        """
        Classify article into categories based on keywords.

        Args:
            article: Article to classify

        Returns:
            List of category names
        """
        # Start with existing categories if any
        matched_categories = set(article.categories) if article.categories else set()

        # Combine title and content for classification
        text = f"{article.title} {article.content or ''} {article.summary or ''}".lower()

        # Check each category
        for category_name, category_config in self.categories.items():
            keywords = category_config.get('keywords', [])

            # Check if any keyword matches
            for keyword in keywords:
                if keyword.lower() in text:
                    matched_categories.add(category_name)
                    break

        # If no category matched, assign 'corporate' as default
        if not matched_categories:
            matched_categories.add('corporate')

        return list(matched_categories)

    def _classify_region(self, article: NewsArticle) -> str:
        """
        Classify article region.

        Args:
            article: Article to classify

        Returns:
            Region name
        """
        text = f"{article.title} {article.content or ''} {article.summary or ''}".lower()

        # Check each region
        region_scores = {}

        for region_name, region_keywords in self.regions.items():
            score = 0
            for keyword in region_keywords:
                if keyword.lower() in text:
                    score += 1

            if score > 0:
                region_scores[region_name] = score

        # Return region with highest score
        if region_scores:
            return max(region_scores, key=region_scores.get)

        # Default to Global
        return 'Global'

    def get_category_display_name(self, category: str) -> str:
        """
        Get display name for category.

        Args:
            category: Category name

        Returns:
            Display name
        """
        category_config = self.categories.get(category, {})
        return category_config.get('display_name', category.title())

    def get_category_emoji(self, category: str) -> str:
        """
        Get emoji for category.

        Args:
            category: Category name

        Returns:
            Emoji
        """
        category_config = self.categories.get(category, {})
        return category_config.get('emoji', '📰')
