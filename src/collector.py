import calendar
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Tuple

import feedparser
import requests
from bs4 import BeautifulSoup

from .models import FeedItem, SourceHealth
from .storage import SeenStorage

USER_AGENT = (
    "Mozilla/5.0 (compatible; TN-DashDiarioBot/2.0; +https://github.com/thalesnola/TN_dashdiario_bot)"
)


def _clean_html(raw_html: str) -> str:
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    text = soup.get_text(separator=" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"https?://\S+", "", text).strip()
    return text


def _parse_entry_date(entry: Any) -> datetime:
    for field in ("published_parsed", "updated_parsed", "created_parsed"):
        parsed = entry.get(field)
        if parsed:
            try:
                ts = calendar.timegm(parsed)
                return datetime.fromtimestamp(ts, tz=timezone.utc)
            except Exception:
                pass
    return datetime.now(timezone.utc)


def _matches_keywords(text: str, keywords: List[str]) -> bool:
    if not keywords:
        return True
    lowered = text.lower()
    for kw in keywords:
        kw_low = kw.lower().strip()
        if not kw_low:
            continue
        if len(kw_low) <= 3:
            if re.search(rf"\b{re.escape(kw_low)}\b", lowered):
                return True
        elif kw_low in lowered:
            return True
    return False


def _fetch_single_source(
    source: Dict[str, Any],
    cutoff: datetime,
    keywords: List[str],
    max_per_source: int,
    rsshub_base: str,
) -> Tuple[List[FeedItem], SourceHealth]:
    name = source["name"]
    stype = source.get("type", "news")
    url = source.get("url", "")

    if stype == "instagram":
        handle = source.get("instagram_handle", "").strip().lstrip("@")
        if not rsshub_base or not handle:
            return [], SourceHealth(
                name=name,
                source_type=stype,
                status="skipped",
                error_message="RSSHUB_BASE_URL não configurado (Instagram RSS opcional).",
            )
        url = f"{rsshub_base.rstrip('/')}/instagram/user/{handle}"

    if not url:
        return [], SourceHealth(
            name=name, source_type=stype, status="skipped", error_message="URL ausente."
        )

    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/xml, text/xml, */*"},
            timeout=15,
        )
        resp.raise_for_status()
        parsed = feedparser.parse(resp.content)
    except Exception as exc:
        return [], SourceHealth(
            name=name,
            source_type=stype,
            status="error",
            error_message=str(exc)[:140],
        )

    items: List[FeedItem] = []
    require_filter = bool(source.get("require_filter", source.get("require_ai_filter", False)))

    for entry in parsed.entries:
        pub_dt = _parse_entry_date(entry)
        if pub_dt < cutoff:
            continue

        title = _clean_html(entry.get("title", "")).strip()
        link = (entry.get("link") or "").strip()
        if not title or not link:
            continue

        raw_summary = (
            entry.get("summary")
            or entry.get("description")
            or (entry.get("content", [{}])[0].get("value", "") if entry.get("content") else "")
        )
        summary = _clean_html(raw_summary)

        if require_filter:
            combined = f"{title} {summary[:400]}"
            if not _matches_keywords(combined, keywords):
                continue

        item_id = SeenStorage.make_id(link, title)
        items.append(
            FeedItem(
                item_id=item_id,
                title=title,
                link=link,
                summary=summary[:700],
                source_name=name,
                source_type=stype,
                lang=source.get("lang", "pt"),
                region=source.get("region", "br"),
                category=source.get("category_hint", "Notícias"),
                priority=int(source.get("priority", 5)),
                published_at=pub_dt,
            )
        )
        if len(items) >= max_per_source:
            break

    status = "ok" if items else "empty"
    return items, SourceHealth(name=name, source_type=stype, status=status, items_found=len(items))


def _fetch_youtube_api(
    yt_cfg: Dict[str, Any],
    cutoff: datetime,
) -> Tuple[List[FeedItem], SourceHealth]:
    """Coletor opcional avançado via YouTube Data API v3 (requer YOUTUBE_API_KEY)."""
    api_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not yt_cfg.get("enabled", False):
        return [], SourceHealth(
            name="YouTube Data API v3",
            source_type="youtube_api",
            status="skipped",
            error_message="Desativado no config/radar.yaml (modo Zero-API ativo).",
        )
    if not api_key:
        return [], SourceHealth(
            name="YouTube Data API v3",
            source_type="youtube_api",
            status="skipped",
            error_message="YOUTUBE_API_KEY não configurada no .env/Secrets.",
        )

    queries = yt_cfg.get("queries", [])
    max_results = int(yt_cfg.get("max_results_per_query", 5))
    region_code = yt_cfg.get("region_code", "BR")
    published_after = cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")

    items: List[FeedItem] = []
    try:
        for query in queries:
            search_resp = requests.get(
                "https://www.googleapis.com/youtube/v3/search",
                params={
                    "part": "snippet",
                    "q": query,
                    "type": "video",
                    "order": "viewCount",
                    "publishedAfter": published_after,
                    "regionCode": region_code,
                    "maxResults": max_results,
                    "key": api_key,
                },
                timeout=15,
            )
            search_resp.raise_for_status()
            search_data = search_resp.json()
            video_ids = [
                it["id"]["videoId"]
                for it in search_data.get("items", [])
                if it.get("id", {}).get("videoId")
            ]
            if not video_ids:
                continue

            stats_resp = requests.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={
                    "part": "snippet,statistics",
                    "id": ",".join(video_ids),
                    "key": api_key,
                },
                timeout=15,
            )
            stats_resp.raise_for_status()
            for vid in stats_resp.json().get("items", []):
                snippet = vid.get("snippet", {})
                stats = vid.get("statistics", {})
                vid_id = vid.get("id", "")
                title = snippet.get("title", "").strip()
                desc = snippet.get("description", "").strip()
                channel = snippet.get("channelTitle", "YouTube")
                pub_str = snippet.get("publishedAt", "")
                try:
                    pub_dt = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
                except Exception:
                    pub_dt = datetime.now(timezone.utc)

                views = int(stats.get("viewCount", 0))
                likes = int(stats.get("likeCount", 0))
                comments = int(stats.get("commentCount", 0))
                link = f"https://www.youtube.com/watch?v={vid_id}"
                summary_metrics = (
                    f"[YouTube API · {views:,} views · {likes:,} likes · {comments:,} comentários] "
                    f"{desc[:320]}"
                ).replace(",", ".")

                items.append(
                    FeedItem(
                        item_id=SeenStorage.make_id(link, title),
                        title=title,
                        link=link,
                        summary=summary_metrics,
                        source_name=f"YouTube · {channel}",
                        source_type="youtube",
                        lang="pt" if region_code.upper() == "BR" else "en",
                        region="br" if region_code.upper() == "BR" else "global",
                        category="YouTube API",
                        priority=9,
                        published_at=pub_dt,
                        metrics={"views": views, "likes": likes, "comments": comments},
                    )
                )
    except Exception as exc:
        return items, SourceHealth(
            name="YouTube Data API v3",
            source_type="youtube_api",
            status="error",
            error_message=str(exc)[:140],
        )

    return items, SourceHealth(
        name="YouTube Data API v3",
        source_type="youtube_api",
        status="ok" if items else "empty",
        items_found=len(items),
    )


def _fetch_meta_api(
    meta_cfg: Dict[str, Any],
    cutoff: datetime,
) -> Tuple[List[FeedItem], SourceHealth]:
    """Coletor opcional avançado via Meta Graph API (requer META_ACCESS_TOKEN e META_IG_USER_ID)."""
    token = os.getenv("META_ACCESS_TOKEN", "").strip()
    ig_user_id = os.getenv("META_IG_USER_ID", "").strip()
    if not meta_cfg.get("enabled", False):
        return [], SourceHealth(
            name="Meta Graph API (Instagram)",
            source_type="meta_api",
            status="skipped",
            error_message="Desativado no config/radar.yaml (modo Zero-API ativo).",
        )
    if not token or not ig_user_id:
        return [], SourceHealth(
            name="Meta Graph API (Instagram)",
            source_type="meta_api",
            status="skipped",
            error_message="META_ACCESS_TOKEN ou META_IG_USER_ID não configurados.",
        )

    hashtags = meta_cfg.get("hashtags", [])
    max_per_tag = int(meta_cfg.get("max_results_per_hashtag", 5))
    graph_base = "https://graph.facebook.com/v21.0"
    items: List[FeedItem] = []

    try:
        for raw_tag in hashtags:
            tag = raw_tag.strip().lstrip("#")
            if not tag:
                continue
            search_resp = requests.get(
                f"{graph_base}/ig_hashtag_search",
                params={"user_id": ig_user_id, "q": tag, "access_token": token},
                timeout=15,
            )
            search_resp.raise_for_status()
            tag_data = search_resp.json().get("data", [])
            if not tag_data:
                continue
            tag_id = tag_data[0]["id"]

            media_resp = requests.get(
                f"{graph_base}/{tag_id}/top_media",
                params={
                    "user_id": ig_user_id,
                    "fields": "id,caption,permalink,timestamp,like_count,comments_count,media_type",
                    "access_token": token,
                },
                timeout=15,
            )
            media_resp.raise_for_status()
            for post in media_resp.json().get("data", [])[:max_per_tag]:
                caption = (post.get("caption") or "").strip()
                link = post.get("permalink") or ""
                if not link:
                    continue
                ts = post.get("timestamp", "")
                try:
                    pub_dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                except Exception:
                    pub_dt = datetime.now(timezone.utc)
                if pub_dt < cutoff:
                    continue

                likes = int(post.get("like_count", 0))
                comments = int(post.get("comments_count", 0))
                mtype = post.get("media_type", "POST")
                title = (caption.splitlines()[0][:110] if caption else f"Destaque #{tag} ({mtype})")
                summary = f"[Meta API · #{tag} · {likes} likes · {comments} comentários] {caption[:300]}"
                items.append(
                    FeedItem(
                        item_id=SeenStorage.make_id(link, title),
                        title=title,
                        link=link,
                        summary=summary,
                        source_name=f"Instagram #{tag}",
                        source_type="instagram",
                        lang="pt",
                        region="br",
                        category="Meta API",
                        priority=9,
                        published_at=pub_dt,
                        metrics={"likes": likes, "comments": comments, "media_type": mtype},
                    )
                )
    except Exception as exc:
        return items, SourceHealth(
            name="Meta Graph API (Instagram)",
            source_type="meta_api",
            status="error",
            error_message=str(exc)[:140],
        )

    return items, SourceHealth(
        name="Meta Graph API (Instagram)",
        source_type="meta_api",
        status="ok" if items else "empty",
        items_found=len(items),
    )


def collect_all_sources(config: Dict[str, Any]) -> Tuple[List[FeedItem], List[SourceHealth]]:
    settings = config.get("settings", {})
    lookback_hours = int(settings.get("lookback_hours", 36))
    max_per_source = int(settings.get("max_items_per_source", 5))
    keywords = config.get("keywords", config.get("ai_keywords", []))
    sources = config.get("sources", [])
    advanced = config.get("advanced_sources", {})
    rsshub_base = os.getenv("RSSHUB_BASE_URL", "").strip()

    cutoff = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)

    all_items: List[FeedItem] = []
    health_list: List[SourceHealth] = []

    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = {
            pool.submit(
                _fetch_single_source, src, cutoff, keywords, max_per_source, rsshub_base
            ): src["name"]
            for src in sources
        }
        for future in as_completed(futures):
            items, health = future.result()
            all_items.extend(items)
            health_list.append(health)

    # Coletores avançados opcionais (YouTube Data API v3 e Meta Graph API)
    if advanced.get("youtube_api"):
        yt_items, yt_health = _fetch_youtube_api(advanced["youtube_api"], cutoff)
        all_items.extend(yt_items)
        health_list.append(yt_health)

    if advanced.get("meta_api"):
        meta_items, meta_health = _fetch_meta_api(advanced["meta_api"], cutoff)
        all_items.extend(meta_items)
        health_list.append(meta_health)

    health_list.sort(key=lambda h: (h.status != "ok", h.name.lower()))
    return all_items, health_list
