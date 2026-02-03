from datetime import datetime, timedelta
from typing import List, Optional

import requests

from src.collectors.base import BaseCollector
from src.models.news_article import NewsArticle
from src.utils.config_loader import config
from src.utils.logger import logger
from src.utils.retry import retry


class NewsAPICollector(BaseCollector):
    """NewsAPI collector for financial news."""

    def __init__(self):
        """Initialize NewsAPI collector."""
        super().__init__('NewsAPI')
        self.api_key = config.get_api_keys()['newsapi']
        self.base_url = 'https://newsapi.org/v2'
        self.newsapi_config = config.main_config.get('newsapi', {})

    def collect(self) -> List[NewsArticle]:
        """
        Collect articles from NewsAPI.

        Returns:
            List of NewsArticle objects
        """
        if not self.api_key:
            logger.warning("NewsAPI key not configured, skipping")
            return []

        if not self.newsapi_config.get('enabled', True):
            logger.info("NewsAPI disabled in config")
            return []

        articles = []

        try:
            # Fetch top headlines
            headlines = self._fetch_top_headlines()
            articles.extend(headlines)

            # Fetch everything (business news)
            everything = self._fetch_everything()
            articles.extend(everything)

            logger.info(f"Total NewsAPI articles collected: {len(articles)}")

        except Exception as e:
            logger.error(f"NewsAPI collection failed: {e}")

        return articles

    @retry(max_attempts=2, delay=2.0)
    def _fetch_top_headlines(self) -> List[NewsArticle]:
        """Fetch top business headlines."""
        params = {
            'apiKey': self.api_key,
            'category': 'business',
            'language': 'en',
            'pageSize': 20,
        }

        country = self.newsapi_config.get('country')
        if country:
            params['country'] = country

        response = requests.get(
            f"{self.base_url}/top-headlines",
            params=params,
            timeout=10
        )
        response.raise_for_status()

        data = response.json()

        if data['status'] != 'ok':
            raise Exception(f"NewsAPI error: {data.get('message', 'Unknown error')}")

        articles = []
        for article_data in data.get('articles', []):
            article = self._parse_article(article_data, weight=25)
            if article:
                articles.append(article)

        logger.info(f"Fetched {len(articles)} top headlines from NewsAPI")
        return articles

    @retry(max_attempts=2, delay=2.0)
    def _fetch_everything(self) -> List[NewsArticle]:
        """Fetch all business news."""
        # Calculate from date (last 24 hours)
        from_date = datetime.now() - timedelta(hours=24)
        from_date_str = from_date.strftime('%Y-%m-%d')

        params = {
            'apiKey': self.api_key,
            'q': 'finance OR stocks OR market OR economy',
            'language': 'en',
            'sortBy': 'publishedAt',
            'from': from_date_str,
            'pageSize': self.newsapi_config.get('max_results', 20),
        }

        sources = self.newsapi_config.get('sources')
        if sources:
            params['sources'] = sources

        response = requests.get(
            f"{self.base_url}/everything",
            params=params,
            timeout=10
        )
        response.raise_for_status()

        data = response.json()

        if data['status'] != 'ok':
            raise Exception(f"NewsAPI error: {data.get('message', 'Unknown error')}")

        articles = []
        for article_data in data.get('articles', []):
            article = self._parse_article(article_data, weight=20)
            if article:
                articles.append(article)

        logger.info(f"Fetched {len(articles)} articles from NewsAPI everything")
        return articles

    def _parse_article(self, data: dict, weight: int) -> Optional[NewsArticle]:
        """
        Parse NewsAPI article data.

        Args:
            data: Article data from NewsAPI
            weight: Source weight

        Returns:
            NewsArticle object or None
        """
        title = data.get('title', '').strip()
        url = data.get('url', '').strip()

        if not title or not url or title == '[Removed]':
            return None

        # Parse published date
        published_str = data.get('publishedAt', '')
        try:
            published_at = datetime.fromisoformat(published_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            published_at = datetime.now()

        # Extract source name
        source_data = data.get('source', {})
        source_name = source_data.get('name', 'NewsAPI')

        # Content and summary
        content = data.get('content', '')
        description = data.get('description', '')

        # Clean content (NewsAPI truncates with [...])
        if content and '[+' in content:
            content = content.split('[+')[0].strip()

        # Use description as summary
        summary = description[:500] if description else None

        # Image
        image_url = data.get('urlToImage')

        # Author
        author = data.get('author')

        return NewsArticle(
            title=title,
            url=url,
            source=source_name,
            published_at=published_at,
            content=content or description,
            summary=summary,
            author=author,
            image_url=image_url,
            raw_data={'weight': weight}
        )
