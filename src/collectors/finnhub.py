from datetime import datetime
from typing import List, Optional

import requests

from src.collectors.base import BaseCollector
from src.models.news_article import NewsArticle
from src.utils.config_loader import config
from src.utils.logger import logger
from src.utils.retry import retry


class FinnhubCollector(BaseCollector):
    """Finnhub API collector for market news."""

    def __init__(self):
        """Initialize Finnhub collector."""
        super().__init__('Finnhub')
        self.api_key = config.get_api_keys()['finnhub']
        self.base_url = 'https://finnhub.io/api/v1'
        self.finnhub_config = config.main_config.get('finnhub', {})

    def collect(self) -> List[NewsArticle]:
        """
        Collect articles from Finnhub.

        Returns:
            List of NewsArticle objects
        """
        if not self.api_key:
            logger.warning("Finnhub API key not configured, skipping")
            return []

        if not self.finnhub_config.get('enabled', True):
            logger.info("Finnhub disabled in config")
            return []

        articles = []

        # Get categories to fetch
        categories = self.finnhub_config.get('categories', ['general'])

        for category in categories:
            try:
                category_articles = self._fetch_market_news(category)
                articles.extend(category_articles)
            except Exception as e:
                logger.error(f"Failed to fetch Finnhub {category} news: {e}")

        logger.info(f"Total Finnhub articles collected: {len(articles)}")
        return articles

    @retry(max_attempts=2, delay=2.0)
    def _fetch_market_news(self, category: str = 'general') -> List[NewsArticle]:
        """
        Fetch market news from Finnhub.

        Args:
            category: News category (general, forex, crypto, merger)

        Returns:
            List of NewsArticle objects
        """
        params = {
            'category': category,
            'token': self.api_key,
        }

        response = requests.get(
            f"{self.base_url}/news",
            params=params,
            timeout=10
        )
        response.raise_for_status()

        data = response.json()

        articles = []
        max_results = self.finnhub_config.get('max_results', 10)

        for article_data in data[:max_results]:
            article = self._parse_article(article_data, category)
            if article:
                articles.append(article)

        logger.info(f"Fetched {len(articles)} {category} articles from Finnhub")
        return articles

    def _parse_article(self, data: dict, category: str) -> Optional[NewsArticle]:
        """
        Parse Finnhub article data.

        Args:
            data: Article data from Finnhub
            category: News category

        Returns:
            NewsArticle object or None
        """
        headline = data.get('headline', '').strip()
        url = data.get('url', '').strip()

        if not headline or not url:
            return None

        # Parse timestamp
        timestamp = data.get('datetime', 0)
        try:
            published_at = datetime.fromtimestamp(timestamp)
        except (ValueError, OSError):
            published_at = datetime.now()

        # Source
        source_name = data.get('source', 'Finnhub')

        # Summary
        summary = data.get('summary', '')[:500] if data.get('summary') else None

        # Image
        image_url = data.get('image')

        # Related symbols
        related = data.get('related', '')

        # Determine category mapping
        category_map = {
            'general': 'stock',
            'forex': 'forex',
            'crypto': 'crypto',
            'merger': 'corporate',
        }
        mapped_category = category_map.get(category, 'stock')

        return NewsArticle(
            title=headline,
            url=url,
            source=source_name,
            published_at=published_at,
            content=summary,
            summary=summary,
            image_url=image_url,
            categories=[mapped_category],
            raw_data={
                'weight': 20,
                'related_symbols': related,
                'category': category,
            }
        )
