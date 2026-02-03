#!/usr/bin/env python3
"""
Daily Financial News Email System - Main Entry Point
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import List

from src.collectors import RSSFeedCollector, NewsAPICollector, FinnhubCollector
from src.email_service.smtp_sender import SMTPSender
from src.email_service.template_engine import EmailTemplateEngine
from src.models.news_article import NewsArticle
from src.processors.cleaner import NewsCleaner
from src.processors.classifier import NewsClassifier
from src.processors.filter import NewsFilter
from src.utils.logger import logger


class FinancialNewsSystem:
    """Main financial news system orchestrator."""

    def __init__(self):
        """Initialize the system."""
        # Collectors
        self.rss_collector = RSSFeedCollector()
        self.newsapi_collector = NewsAPICollector()
        self.finnhub_collector = FinnhubCollector()

        # Processors
        self.cleaner = NewsCleaner()
        self.classifier = NewsClassifier()
        self.filter = NewsFilter()

        # Email service
        self.template_engine = EmailTemplateEngine()
        self.smtp_sender = SMTPSender()

    def run(self) -> bool:
        """
        Run the complete news collection and email sending pipeline.

        Returns:
            True if successful
        """
        logger.info("=" * 80)
        logger.info("Starting Daily Financial News Collection")
        logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 80)

        try:
            # Step 1: Collect news from all sources
            logger.info("Step 1: Collecting news from all sources...")
            articles = self._collect_news()

            if not articles:
                logger.warning("No articles collected. Exiting.")
                return False

            logger.info(f"Collected {len(articles)} total articles")

            # Step 2: Clean and deduplicate
            logger.info("Step 2: Cleaning and deduplicating articles...")
            articles = self.cleaner.deduplicate(articles)
            articles = [self.cleaner.clean_article(a) for a in articles]

            # Step 3: Classify articles
            logger.info("Step 3: Classifying articles...")
            articles = self.classifier.classify(articles)

            # Step 4: Filter and score articles
            logger.info("Step 4: Filtering and scoring articles...")
            articles = self.filter.filter_and_score(articles)

            if not articles:
                logger.warning("No articles passed filtering. Exiting.")
                return False

            logger.info(f"Final article count: {len(articles)}")

            # Step 5: Generate email content
            logger.info("Step 5: Generating email content...")
            email_content = self.template_engine.render(articles)

            # Step 6: Send email
            logger.info("Step 6: Sending email...")
            success = self.smtp_sender.send(email_content)

            if success:
                logger.info("✅ Daily financial news email sent successfully!")
            else:
                logger.error("❌ Failed to send email")

            logger.info("=" * 80)
            return success

        except Exception as e:
            logger.error(f"System error: {e}", exc_info=True)
            return False

    def _collect_news(self) -> List[NewsArticle]:
        """
        Collect news from all sources in parallel.

        Returns:
            Combined list of articles from all sources
        """
        all_articles = []

        # Use ThreadPoolExecutor for parallel collection
        with ThreadPoolExecutor(max_workers=3) as executor:
            # Submit collection tasks
            rss_future = executor.submit(self._safe_collect, self.rss_collector)
            newsapi_future = executor.submit(self._safe_collect, self.newsapi_collector)
            finnhub_future = executor.submit(self._safe_collect, self.finnhub_collector)

            # Collect results
            rss_articles = rss_future.result()
            newsapi_articles = newsapi_future.result()
            finnhub_articles = finnhub_future.result()

            all_articles.extend(rss_articles)
            all_articles.extend(newsapi_articles)
            all_articles.extend(finnhub_articles)

        logger.info(
            f"Collection summary: RSS={len(rss_articles)}, "
            f"NewsAPI={len(newsapi_articles)}, Finnhub={len(finnhub_articles)}"
        )

        return all_articles

    def _safe_collect(self, collector) -> List[NewsArticle]:
        """
        Safely collect from a collector with error handling.

        Args:
            collector: Collector instance

        Returns:
            List of articles (empty if error)
        """
        try:
            return collector.collect()
        except Exception as e:
            logger.error(f"Collector {collector.name} failed: {e}")
            return []


def main():
    """Main entry point."""
    try:
        system = FinancialNewsSystem()
        success = system.run()

        if success:
            logger.info("Program completed successfully")
            exit(0)
        else:
            logger.error("Program completed with errors")
            exit(1)

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        exit(1)


if __name__ == "__main__":
    main()
