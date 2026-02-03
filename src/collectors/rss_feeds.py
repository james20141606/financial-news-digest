import re
from datetime import datetime
from typing import List, Optional
from urllib.parse import urlparse

import feedparser
import requests
from bs4 import BeautifulSoup

from src.collectors.base import BaseCollector
from src.models.news_article import NewsArticle
from src.utils.config_loader import config
from src.utils.logger import logger
from src.utils.retry import retry


class RSSFeedCollector(BaseCollector):
    """RSS feed collector with full content extraction."""

    def __init__(self):
        """Initialize RSS feed collector."""
        super().__init__('RSS Feeds')
        self.feeds = config.main_config.get('rss_feeds', [])
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                         'AppleWebKit/537.36 (KHTML, like Gecko) '
                         'Chrome/91.0.4472.124 Safari/537.36'
        }

    def collect(self) -> List[NewsArticle]:
        """
        Collect articles from RSS feeds.

        Returns:
            List of NewsArticle objects
        """
        articles = []

        for feed_config in self.feeds:
            try:
                feed_articles = self._fetch_feed(feed_config)
                articles.extend(feed_articles)
                logger.info(
                    f"Collected {len(feed_articles)} articles from {feed_config['name']}"
                )
            except Exception as e:
                logger.error(f"Failed to fetch feed {feed_config['name']}: {e}")

        logger.info(f"Total RSS articles collected: {len(articles)}")
        return articles

    @retry(max_attempts=3, delay=2.0, exceptions=(Exception,))
    def _fetch_feed(self, feed_config: dict) -> List[NewsArticle]:
        """
        Fetch and parse a single RSS feed.

        Args:
            feed_config: Feed configuration dictionary

        Returns:
            List of NewsArticle objects
        """
        feed_url = feed_config['url']
        source_name = feed_config['name']
        category = feed_config.get('category', 'general')
        weight = feed_config.get('weight', 15)

        # Parse RSS feed
        feed = feedparser.parse(feed_url)

        if feed.bozo:
            logger.warning(f"Feed parsing warning for {source_name}: {feed.bozo_exception}")

        articles = []

        for entry in feed.entries[:20]:  # Limit to 20 most recent
            try:
                article = self._parse_entry(entry, source_name, category, weight)
                if article:
                    articles.append(article)
            except Exception as e:
                logger.warning(f"Failed to parse entry from {source_name}: {e}")

        return articles

    def _parse_entry(
        self,
        entry: feedparser.FeedParserDict,
        source_name: str,
        category: str,
        weight: int
    ) -> Optional[NewsArticle]:
        """
        Parse a single feed entry into NewsArticle.

        Args:
            entry: Feed entry
            source_name: Source name
            category: Article category
            weight: Source weight

        Returns:
            NewsArticle object or None
        """
        # Extract basic fields
        title = entry.get('title', '').strip()
        url = entry.get('link', '').strip()

        if not title or not url:
            return None

        # Parse published date
        published_at = self._parse_date(entry)

        # Extract summary/content
        content = self._extract_content(entry)
        summary = entry.get('summary', '')[:500] if entry.get('summary') else None

        # Extract author
        author = entry.get('author') or entry.get('dc_creator')

        # Extract image
        image_url = self._extract_image(entry)

        # Create article
        article = NewsArticle(
            title=title,
            url=url,
            source=source_name,
            published_at=published_at,
            content=content,
            summary=summary,
            author=author,
            image_url=image_url,
            categories=[category],
            raw_data={'weight': weight}
        )

        # Try to fetch full content if RSS content is too short
        if article.content_length < 200:
            full_content = self._fetch_full_content(url)
            if full_content:
                article.content = full_content

        return article

    def _parse_date(self, entry: feedparser.FeedParserDict) -> datetime:
        """Parse published date from entry."""
        date_fields = ['published_parsed', 'updated_parsed', 'created_parsed']

        for field in date_fields:
            if hasattr(entry, field) and getattr(entry, field):
                time_struct = getattr(entry, field)
                return datetime(*time_struct[:6])

        # Default to now if no date found
        return datetime.now()

    def _extract_content(self, entry: feedparser.FeedParserDict) -> Optional[str]:
        """Extract content from entry."""
        # Try content field first
        if hasattr(entry, 'content') and entry.content:
            content_list = entry.content
            if content_list and len(content_list) > 0:
                html_content = content_list[0].get('value', '')
                return self._clean_html(html_content)

        # Try description
        if hasattr(entry, 'description') and entry.description:
            return self._clean_html(entry.description)

        # Try summary
        if hasattr(entry, 'summary') and entry.summary:
            return self._clean_html(entry.summary)

        return None

    def _extract_image(self, entry: feedparser.FeedParserDict) -> Optional[str]:
        """Extract image URL from entry."""
        # Try media content
        if hasattr(entry, 'media_content') and entry.media_content:
            for media in entry.media_content:
                if media.get('medium') == 'image' or 'image' in media.get('type', ''):
                    return media.get('url')

        # Try media thumbnail
        if hasattr(entry, 'media_thumbnail') and entry.media_thumbnail:
            return entry.media_thumbnail[0].get('url')

        # Try enclosures
        if hasattr(entry, 'enclosures') and entry.enclosures:
            for enclosure in entry.enclosures:
                if 'image' in enclosure.get('type', ''):
                    return enclosure.get('href')

        # Try to extract from content
        if hasattr(entry, 'content') and entry.content:
            html_content = entry.content[0].get('value', '')
            img_match = re.search(r'<img[^>]+src="([^"]+)"', html_content)
            if img_match:
                return img_match.group(1)

        return None

    @retry(max_attempts=2, delay=1.0)
    def _fetch_full_content(self, url: str) -> Optional[str]:
        """
        Fetch full article content from URL.

        Args:
            url: Article URL

        Returns:
            Full content text or None
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'lxml')

            # Remove script, style, nav, footer
            for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                tag.decompose()

            # Try common article selectors
            selectors = [
                'article',
                '.article-body',
                '.story-body',
                '.post-content',
                '.entry-content',
                '.content-body',
                '[itemprop="articleBody"]',
                'div[class*="article"]',
                'div[class*="content"]',
            ]

            for selector in selectors:
                article_elem = soup.select_one(selector)
                if article_elem:
                    # Extract text from paragraphs
                    paragraphs = article_elem.find_all(['p', 'h2', 'h3'])
                    content = '\n\n'.join(p.get_text().strip() for p in paragraphs if p.get_text().strip())

                    if len(content) > 200:
                        return content

            # Fallback: get all paragraphs
            paragraphs = soup.find_all('p')
            content = '\n\n'.join(p.get_text().strip() for p in paragraphs if p.get_text().strip())

            return content if len(content) > 200 else None

        except Exception as e:
            logger.debug(f"Failed to fetch full content from {url}: {e}")
            return None

    def _clean_html(self, html_text: str) -> str:
        """Clean HTML tags from text."""
        if not html_text:
            return ''

        soup = BeautifulSoup(html_text, 'html.parser')

        # Remove script and style elements
        for tag in soup(['script', 'style']):
            tag.decompose()

        # Get text
        text = soup.get_text()

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)

        return text
