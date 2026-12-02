import re
import time
from collections import Counter
from datetime import datetime, timezone
from typing import Dict, List, Set

from deep_translator import GoogleTranslator, MyMemoryTranslator

from .models import (
    DigestAnalytics,
    FeedItem,
    HashtagStat,
    InsightItem,
    ProcessedDigest,
    TopicStat,
)
from .storage import SeenStorage

STOPWORDS = {
    "the", "a", "an", "and", "or", "for", "to", "of", "in", "on", "with", "is", "are",
    "new", "how", "why", "what", "from", "by", "at", "as", "that", "this", "its", "it",
    "your", "you", "more", "about", "into", "over", "after", "their", "they", "will",
    "o", "a", "os", "as", "de", "do", "da", "dos", "das", "em", "no", "na", "para",
    "com", "por", "um", "uma", "e", "que", "como", "sobre", "seu", "sua", "mais", "dos",
    "das", "nos", "nas", "pelo", "pela", "entre", "pode", "podem", "está", "estão",
    "ser", "tem", "são", "muito", "agora", "hoje", "novo", "nova", "novos", "novas",
}

DEFAULT_TAXONOMY: Dict[str, List[str]] = {
    "Tendências & Mercado": ["mercado", "tendência", "trend", "crescimento", "estratégia"],
    "Inovação & Tecnologia": ["tecnologia", "ia", "ai", "inovação", "automação", "dados"],
    "Conteúdo & Audiência": ["audiência", "engajamento", "retenção", "alcance", "conteúdo"],
}


def _tokenize(text: str) -> Set[str]:
    words = re.findall(r"[a-zA-Z0-9À-ÿ]{3,}", text.lower())
    return {w for w in words if w not in STOPWORDS}


def _jaccard(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def _detect_topics(
    item: FeedItem,
    topic_taxonomy: Dict[str, List[str]] | None = None,
) -> List[str]:
    taxonomy = topic_taxonomy or DEFAULT_TAXONOMY
    text = f"{item.title} {item.summary[:350]} {item.category}".lower()
    scored: List[tuple] = []
    for topic_name, keywords in taxonomy.items():
        hits = 0
        for kw in keywords:
            kw_low = kw.lower().strip()
            if not kw_low:
                continue
            if len(kw_low) <= 3:
                if re.search(rf"\b{re.escape(kw_low)}\b", text):
                    hits += 1
            elif kw_low in text:
                hits += 1
        if hits > 0:
            scored.append((hits, topic_name))

    scored.sort(key=lambda x: x[0], reverse=True)
    if scored:
        return [name for _, name in scored[:2]]

    return [item.category] if item.category else [next(iter(taxonomy.keys()))]


def _extract_hashtags(
    item: FeedItem,
    topic_taxonomy: Dict[str, List[str]] | None = None,
) -> List[str]:
    """Extrai hashtags explícitas (#tag) ou gera hashtags limpas a partir dos termos-chave detectados."""
    combined = f"{item.title_pt or item.title} {item.summary_pt or item.summary}"
    explicit = re.findall(r"#([A-Za-zÀ-ÿ0-9_]{3,28})", combined)
    tags: List[str] = []
    seen_low: Set[str] = set()

    for raw in explicit:
        norm = f"#{raw}"
        if norm.lower() not in seen_low:
            tags.append(norm)
            seen_low.add(norm.lower())

    taxonomy = topic_taxonomy or DEFAULT_TAXONOMY
    lowered = combined.lower()
    for _, kws in taxonomy.items():
        for kw in kws:
            kw_clean = kw.strip().lower()
            if len(kw_clean) < 3:
                continue
            matched = (
                bool(re.search(rf"\b{re.escape(kw_clean)}\b", lowered))
                if len(kw_clean) <= 3
                else (kw_clean in lowered)
            )
            if matched:
                camel = "".join(part.capitalize() for part in re.split(r"[\s\-_/]+", kw_clean) if part)
                camel = re.sub(r"[^A-Za-zÀ-ÿ0-9]", "", camel)
                if len(camel) >= 3:
                    tag = f"#{camel}"
                    if tag.lower() not in seen_low:
                        tags.append(tag)
                        seen_low.add(tag.lower())
            if len(tags) >= 4:
                break
        if len(tags) >= 4:
            break

    if not tags and item.category:
        cat_clean = re.sub(r"[^A-Za-zÀ-ÿ0-9]", "", item.category.title())
        if cat_clean:
            tags.append(f"#{cat_clean}")

    return tags[:4]


def _shorten_summary(text: str, max_chars: int = 300) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    picked: List[str] = []
    total = 0
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        if total + len(s) <= max_chars or not picked:
            picked.append(s)
            total += len(s) + 1
        if len(picked) >= 2 or total >= max_chars:
            break
    result = " ".join(picked).strip()
    if len(result) > max_chars + 40:
        result = result[:max_chars].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    return result


def _translate_batch_to_pt(texts: List[str]) -> List[str]:
    if not texts:
        return []
    results = list(texts)
    sep = "\n@@@\n"
    translator = GoogleTranslator(source="en", target="pt")

    batches: List[List[int]] = []
    current_batch: List[int] = []
    current_len = 0
    for idx, t in enumerate(texts):
        if not t or len(t.strip()) < 3:
            continue
        if current_batch and (current_len + len(t) + len(sep) > 3200):
            batches.append(current_batch)
            current_batch = []
            current_len = 0
        current_batch.append(idx)
        current_len += len(t) + len(sep)
    if current_batch:
        batches.append(current_batch)

    for b_idx, indices in enumerate(batches):
        if b_idx > 0:
            time.sleep(1.1)
        joined = sep.join(texts[i] for i in indices)
        translated_chunk = None
        try:
            translated_chunk = translator.translate(joined)
        except Exception:
            translated_chunk = None

        if translated_chunk:
            parts = [p.strip() for p in re.split(r"\s*@@@\s*", translated_chunk)]
            if len(parts) == len(indices):
                for i, p in zip(indices, parts):
                    if p:
                        results[i] = p
                continue

        mm = MyMemoryTranslator(source="en-US", target="pt-BR")
        for i in indices:
            try:
                t_one = mm.translate(texts[i][:480])
                if t_one:
                    results[i] = t_one.strip()
                time.sleep(0.35)
            except Exception:
                pass

    return results


def _translate_items_in_place(items: List[FeedItem]) -> None:
    en_titles_idx: List[int] = []
    en_titles_txt: List[str] = []
    en_sums_idx: List[int] = []
    en_sums_txt: List[str] = []

    for idx, it in enumerate(items):
        clean_sum = _shorten_summary(it.summary, max_chars=280)
        if it.lang == "pt":
            it.title_pt = it.title_pt or it.title
            it.summary_pt = it.summary_pt or clean_sum or f"Novo conteúdo publicado em {it.source_name}."
        else:
            it.title_pt = it.title_pt or it.title
            en_titles_idx.append(idx)
            en_titles_txt.append(it.title)
            if clean_sum:
                it.summary_pt = clean_sum
                en_sums_idx.append(idx)
                en_sums_txt.append(clean_sum)
            else:
                it.summary_pt = f"Novo destaque publicado por {it.source_name} ({it.category})."

    if en_titles_txt:
        tr_titles = _translate_batch_to_pt(en_titles_txt)
        for idx, tr in zip(en_titles_idx, tr_titles):
            items[idx].title_pt = tr

    if en_sums_txt:
        tr_sums = _translate_batch_to_pt(en_sums_txt)
        for idx, tr in zip(en_sums_idx, tr_sums):
            items[idx].summary_pt = tr


def _build_insights(
    all_unique: List[FeedItem],
    top_topics: List[TopicStat],
    top_hashtags: List[HashtagStat],
) -> List[InsightItem]:
    insights: List[InsightItem] = []
    if not all_unique:
        return insights

    if top_topics:
        leader = top_topics[0]
        insights.append(
            InsightItem(
                badge="🔥 Tema Dominante",
                title=f"{leader.name} concentra {leader.share_pct:.0f}% do volume analisado",
                description=(
                    f"Com {leader.count} publicações únicas ({leader.br_count} BR · {leader.global_count} Global), "
                    f"este é o eixo de maior tração para pautas imediatas, conteúdo topo de funil e captação de atenção."
                ),
            )
        )

    multi_covered = [it for it in all_unique if it.related_sources]
    if multi_covered:
        best = max(multi_covered, key=lambda x: len(x.related_sources))
        insights.append(
            InsightItem(
                badge="🎯 Alta Convergência",
                title=f"Assunto repercutido em {len(best.related_sources) + 1} fontes simultâneas",
                description=(
                    f"\"{best.title_pt or best.title}\" apareceu em múltiplas fontes ({best.source_name} e correlatas) — "
                    f"sinal forte de tendência quente para posicionamento rápido ou campanha reativa."
                ),
            )
        )

    if top_hashtags:
        tags_str = ", ".join(h.tag for h in top_hashtags[:3])
        insights.append(
            InsightItem(
                badge="📣 Radar de Campanhas & Leads",
                title=f"Hashtags e termos com maior recorrência: {tags_str}",
                description=(
                    "Use estes termos em títulos, legendas, anúncios e criativos de redes sociais; "
                    "no consolidado mensal/anual eles ajudam a orientar reposicionamento de marca e geração de leads."
                ),
            )
        )

    return insights


def build_analytics(raw_count: int, all_unique: List[FeedItem]) -> DigestAnalytics:
    total_unique = len(all_unique)
    topic_buckets: Dict[str, List[FeedItem]] = {}
    hashtag_counter: Counter = Counter()

    for it in all_unique:
        for topic in it.topics:
            topic_buckets.setdefault(topic, []).append(it)
        for tag in set(it.hashtags):
            hashtag_counter[tag] += 1

    ranked_topics = sorted(topic_buckets.items(), key=lambda kv: len(kv[1]), reverse=True)
    top_topics: List[TopicStat] = []

    for topic_name, bucket in ranked_topics[:4]:
        cnt = len(bucket)
        share = round((cnt / total_unique) * 100.0, 1) if total_unique else 0.0
        br_cnt = sum(1 for x in bucket if x.region == "br")
        global_cnt = cnt - br_cnt
        by_type = dict(Counter(x.source_type for x in bucket))
        top_sources = [src for src, _ in Counter(x.source_name for x in bucket).most_common(4)]
        sample_titles = [x.title_pt or x.title for x in bucket[:3]]
        top_topics.append(
            TopicStat(
                name=topic_name,
                count=cnt,
                share_pct=share,
                global_count=global_cnt,
                br_count=br_cnt,
                by_type=by_type,
                top_sources=top_sources,
                sample_titles=sample_titles,
            )
        )

    top_hashtags: List[HashtagStat] = []
    for tag, cnt in hashtag_counter.most_common(6):
        share = round((cnt / total_unique) * 100.0, 1) if total_unique else 0.0
        top_hashtags.append(HashtagStat(tag=tag, count=cnt, share_pct=share))

    insights = _build_insights(all_unique, top_topics, top_hashtags)

    return DigestAnalytics(
        total_raw=raw_count,
        total_unique=total_unique,
        top_topics=top_topics,
        top_hashtags=top_hashtags,
        insights=insights,
    )


def process_items(
    raw_items: List[FeedItem],
    storage: SeenStorage,
    max_total_items: int = 20,
    ignore_seen: bool = False,
    topic_taxonomy: Dict[str, List[str]] | None = None,
) -> ProcessedDigest:
    fresh = raw_items if ignore_seen else [it for it in raw_items if not storage.is_seen(it.item_id)]
    if not fresh:
        return ProcessedDigest(
            items=[],
            analytics=DigestAnalytics(total_raw=len(raw_items), total_unique=0),
        )

    now = datetime.now(timezone.utc)
    for it in fresh:
        age_hours = max(0.0, (now - it.published_at).total_seconds() / 3600.0)
        recency_bonus = max(0.0, 5.0 - (age_hours / 8.0))
        it.topics = _detect_topics(it, topic_taxonomy=topic_taxonomy)
        it.score = it.priority + recency_bonus

    fresh.sort(key=lambda x: x.score, reverse=True)

    merged: List[FeedItem] = []
    token_cache: List[Set[str]] = []

    for it in fresh:
        tokens = _tokenize(it.title)
        matched_idx = None
        for idx, existing_tokens in enumerate(token_cache):
            if _jaccard(tokens, existing_tokens) >= 0.48:
                matched_idx = idx
                break

        if matched_idx is not None:
            parent = merged[matched_idx]
            if parent.source_name != it.source_name:
                parent.related_sources.append(
                    {"source": it.source_name, "title": it.title, "link": it.link}
                )
                parent.score += 1.5
        else:
            merged.append(it)
            token_cache.append(tokens)

    merged.sort(key=lambda x: x.score, reverse=True)
    selected = merged[:max_total_items]

    _translate_items_in_place(selected)

    for it in merged:
        it.hashtags = _extract_hashtags(it, topic_taxonomy=topic_taxonomy)

    analytics = build_analytics(len(raw_items), merged)
    return ProcessedDigest(items=selected, analytics=analytics)
