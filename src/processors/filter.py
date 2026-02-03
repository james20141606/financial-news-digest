from collections import defaultdict
from typing import Dict, List

from src.models.news_article import NewsArticle
from src.utils.config_loader import config
from src.utils.logger import logger


class NewsFilter:
    """Filter and score news articles."""

    def __init__(self):
        """Initialize news filter."""
        self.filter_config = config.main_config['processing']['filter']
        self.scoring_config = config.main_config['processing']['scoring']
        self.source_weights = config.categories_config['source_weights']

        self.min_importance_score = self.filter_config['min_importance_score']
        self.max_per_category = self.filter_config['max_articles_per_category']
        self.min_content_length = self.filter_config['min_content_length']

    def filter_and_score(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """
        Filter and score articles.

        Args:
            articles: List of articles to filter

        Returns:
            Filtered and scored articles
        """
        # Score all articles
        for article in articles:
            article.importance_score = self._calculate_importance_score(article)

        # Filter by minimum score
        filtered = [
            article for article in articles
            if article.importance_score >= self.min_importance_score
        ]

        logger.info(
            f"Filtered by importance score: {len(articles)} -> {len(filtered)} "
            f"(min score: {self.min_importance_score})"
        )

        # Filter by content length
        filtered = [
            article for article in filtered
            if article.content_length >= self.min_content_length
        ]

        logger.info(
            f"Filtered by content length: {len(filtered)} articles "
            f"(min length: {self.min_content_length})"
        )

        # Limit per category
        filtered = self._limit_per_category(filtered)

        return filtered

    def _calculate_importance_score(self, article: NewsArticle) -> float:
        """
        Calculate importance score for article.

        Score components:
        - Source weight: 0-30
        - Keyword match: 0-30
        - Timeliness: 0-20
        - Content length: 0-10
        - Has image: 0-10

        Args:
            article: Article to score

        Returns:
            Importance score (0-100)
        """
        score = 0.0

        # 1. Source weight (0-30)
        source_weight = self._get_source_weight(article.source)
        score += source_weight

        # 2. Keyword match score (0-30)
        keyword_score = self._calculate_keyword_score(article)
        score += keyword_score

        # 3. Timeliness score (0-20)
        timeliness_score = self._calculate_timeliness_score(article)
        score += timeliness_score

        # 4. Content length score (0-10)
        content_score = min(10, article.content_length / 100)
        score += content_score

        # 5. Has image (0-10)
        if article.has_image:
            score += 10

        logger.debug(
            f"Article score: {score:.1f} | {article.title[:50]}... | "
            f"source={source_weight}, keywords={keyword_score:.1f}, "
            f"time={timeliness_score:.1f}, content={content_score:.1f}, "
            f"image={10 if article.has_image else 0}"
        )

        return score

    def _get_source_weight(self, source: str) -> float:
        """Get source weight from config."""
        # Check exact match
        if source in self.source_weights:
            return self.source_weights[source]

        # Check partial match
        for source_name, weight in self.source_weights.items():
            if source_name.lower() in source.lower():
                return weight

        # Default weight
        return self.source_weights.get('default', 15)

    def _calculate_keyword_score(self, article: NewsArticle) -> float:
        """
        Calculate keyword match score based on important financial keywords.

        Args:
            article: Article to score

        Returns:
            Keyword score (0-30)
        """
        text = f"{article.title} {article.content or ''} {article.summary or ''}".lower()

        # High-value keywords (worth more points)
        high_value_keywords = [
            'federal reserve', 'fed', 'interest rate', 'inflation', 'gdp',
            'recession', 'earnings', 'ipo', 'merger', 'acquisition',
            'stock market', 'dow jones', 's&p 500', 'nasdaq', 'bitcoin',
            'cryptocurrency', 'oil price', 'gold', 'dollar', 'euro',
            'trade war', 'tariff', 'unemployment', 'central bank'
        ]

        # Medium-value keywords
        medium_value_keywords = [
            'stock', 'shares', 'equity', 'market', 'trading', 'investor',
            'economy', 'economic', 'finance', 'financial', 'company',
            'corporate', 'business', 'revenue', 'profit', 'loss'
        ]

        score = 0.0

        # Count high-value keyword matches (2 points each, max 20)
        for keyword in high_value_keywords:
            if keyword in text:
                score += 2
                if score >= 20:
                    break

        # Count medium-value keyword matches (1 point each, max 10)
        if score < 20:
            for keyword in medium_value_keywords:
                if keyword in text:
                    score += 1
                    if score >= 30:
                        break

        return min(score, 30)

    def _calculate_timeliness_score(self, article: NewsArticle) -> float:
        """
        Calculate timeliness score.

        Args:
            article: Article to score

        Returns:
            Timeliness score (0-20)
        """
        age_hours = article.age_hours

        if age_hours < 2:
            return 20
        elif age_hours < 6:
            return 15
        elif age_hours < 12:
            return 10
        elif age_hours < 24:
            return 5
        else:
            return 0

    def _limit_per_category(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """
        Limit number of articles per category.

        Args:
            articles: List of articles

        Returns:
            Limited articles
        """
        # Group by category
        category_articles = defaultdict(list)

        for article in articles:
            # Articles can have multiple categories
            for category in article.categories:
                category_articles[category].append(article)

        # Sort each category by score and take top N
        selected_articles = []
        selected_ids = set()

        for category, cat_articles in category_articles.items():
            # Sort by importance score
            sorted_articles = sorted(
                cat_articles,
                key=lambda x: x.importance_score,
                reverse=True
            )

            # Take top N
            for article in sorted_articles[:self.max_per_category]:
                # Use URL as unique identifier
                if article.url not in selected_ids:
                    selected_articles.append(article)
                    selected_ids.add(article.url)

        logger.info(
            f"Limited per category: {len(selected_articles)} articles "
            f"(max {self.max_per_category} per category)"
        )

        # Sort by score for final output
        selected_articles.sort(key=lambda x: x.importance_score, reverse=True)

        return selected_articles
