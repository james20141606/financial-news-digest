from difflib import SequenceMatcher
from typing import List

from src.models.news_article import NewsArticle
from src.utils.config_loader import config
from src.utils.logger import logger


class NewsCleaner:
    """News deduplication and cleaning."""

    def __init__(self):
        """Initialize news cleaner."""
        self.dedup_config = config.main_config['processing']['dedup']
        self.similarity_threshold = self.dedup_config['title_similarity_threshold']
        self.time_window_hours = self.dedup_config['time_window_hours']

    def deduplicate(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """
        Remove duplicate articles based on title similarity.

        Args:
            articles: List of articles to deduplicate

        Returns:
            Deduplicated list of articles
        """
        if not articles:
            return []

        # Sort by published date (newest first)
        sorted_articles = sorted(articles, key=lambda x: x.published_at, reverse=True)

        unique_articles = []
        seen_titles = []

        for article in sorted_articles:
            # Check if article is too old
            if article.age_hours > self.time_window_hours:
                continue

            # Check title similarity with existing articles
            is_duplicate = False
            for seen_title in seen_titles:
                similarity = self._calculate_similarity(article.title, seen_title)
                if similarity >= self.similarity_threshold:
                    is_duplicate = True
                    logger.debug(
                        f"Duplicate found: '{article.title}' similar to '{seen_title}' "
                        f"(similarity: {similarity:.2f})"
                    )
                    break

            if not is_duplicate:
                unique_articles.append(article)
                seen_titles.append(article.title)

        logger.info(
            f"Deduplication: {len(articles)} -> {len(unique_articles)} "
            f"({len(articles) - len(unique_articles)} duplicates removed)"
        )

        return unique_articles

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0.0 to 1.0)
        """
        # Normalize texts
        text1 = text1.lower().strip()
        text2 = text2.lower().strip()

        # Use SequenceMatcher for similarity
        return SequenceMatcher(None, text1, text2).ratio()

    def clean_article(self, article: NewsArticle) -> NewsArticle:
        """
        Clean individual article.

        Args:
            article: Article to clean

        Returns:
            Cleaned article
        """
        # Clean title
        article.title = self._clean_text(article.title)

        # Clean content
        if article.content:
            article.content = self._clean_text(article.content)

        # Clean summary
        if article.summary:
            article.summary = self._clean_text(article.summary)

        return article

    def _clean_text(self, text: str) -> str:
        """
        Clean text by removing extra whitespace.

        Args:
            text: Text to clean

        Returns:
            Cleaned text
        """
        if not text:
            return text

        # Remove extra whitespace
        text = ' '.join(text.split())

        return text
