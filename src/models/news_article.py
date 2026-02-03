from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class NewsArticle:
    """Data model for a news article."""

    title: str
    url: str
    source: str
    published_at: datetime

    # Optional fields
    content: Optional[str] = None
    summary: Optional[str] = None
    author: Optional[str] = None
    image_url: Optional[str] = None

    # Processing fields
    categories: List[str] = field(default_factory=list)
    region: Optional[str] = None
    importance_score: float = 0.0

    # Metadata
    raw_data: dict = field(default_factory=dict)

    def __post_init__(self):
        """Convert string datetime to datetime object if needed."""
        if isinstance(self.published_at, str):
            try:
                self.published_at = datetime.fromisoformat(self.published_at.replace('Z', '+00:00'))
            except ValueError:
                from dateutil import parser
                self.published_at = parser.parse(self.published_at)

    @property
    def content_length(self) -> int:
        """Get content length."""
        return len(self.content) if self.content else 0

    @property
    def has_image(self) -> bool:
        """Check if article has an image."""
        return bool(self.image_url)

    @property
    def age_hours(self) -> float:
        """Get article age in hours."""
        return (datetime.now(self.published_at.tzinfo or None) - self.published_at).total_seconds() / 3600

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'title': self.title,
            'url': self.url,
            'source': self.source,
            'published_at': self.published_at.isoformat(),
            'content': self.content,
            'summary': self.summary,
            'author': self.author,
            'image_url': self.image_url,
            'categories': self.categories,
            'region': self.region,
            'importance_score': self.importance_score,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'NewsArticle':
        """Create from dictionary."""
        return cls(**{k: v for k, v in data.items() if k != 'raw_data'})
