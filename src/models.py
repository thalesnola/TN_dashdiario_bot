from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class FeedItem:
    item_id: str
    title: str
    link: str
    summary: str
    source_name: str
    source_type: str  # news, podcast, youtube, instagram, meta_api, youtube_api
    lang: str         # en, pt
    region: str       # global, br
    category: str
    priority: int
    published_at: datetime
    title_pt: str = ""
    summary_pt: str = ""
    related_sources: List[dict] = field(default_factory=list)
    score: float = 0.0
    topics: List[str] = field(default_factory=list)
    hashtags: List[str] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)  # views, likes, comments (APIs avançadas)


@dataclass
class SourceHealth:
    name: str
    source_type: str
    status: str       # ok, empty, skipped, error
    items_found: int = 0
    error_message: Optional[str] = None


@dataclass
class TopicStat:
    name: str
    count: int
    share_pct: float
    global_count: int
    br_count: int
    by_type: Dict[str, int] = field(default_factory=dict)
    top_sources: List[str] = field(default_factory=list)
    sample_titles: List[str] = field(default_factory=list)


@dataclass
class HashtagStat:
    tag: str
    count: int
    share_pct: float


@dataclass
class InsightItem:
    badge: str
    title: str
    description: str


@dataclass
class DigestAnalytics:
    total_raw: int
    total_unique: int
    top_topics: List[TopicStat] = field(default_factory=list)
    top_hashtags: List[HashtagStat] = field(default_factory=list)
    insights: List[InsightItem] = field(default_factory=list)


@dataclass
class ProcessedDigest:
    items: List[FeedItem]
    analytics: DigestAnalytics
