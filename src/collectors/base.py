from abc import ABC, abstractmethod
from typing import List

from src.models.news_article import NewsArticle


class BaseCollector(ABC):
    """Abstract base class for news collectors."""

    def __init__(self, name: str):
        """
        Initialize collector.

        Args:
            name: Collector name
        """
        self.name = name

    @abstractmethod
    def collect(self) -> List[NewsArticle]:
        """
        Collect news articles.

        Returns:
            List of NewsArticle objects
        """
        pass

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"
