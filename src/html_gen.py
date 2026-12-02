import base64
import html
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from zoneinfo import ZoneInfo

from .models import DigestAnalytics, FeedItem, SourceHealth

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

TYPE_LABELS = {
    "news": "Artigo / Portal",
    "podcast": "Podcast",
    "youtube": "YouTube",
    "instagram": "Instagram",
    "youtube_api": "YouTube API",
    "meta_api": "Meta API",
}

TOPIC_COLORS = ["#60a5fa", "#a78bfa", "#34d399", "#f59e0b"]
HASHTAG_COLORS = ["#38bdf8", "#818cf8", "#c084fc", "#34d399", "#fbbf24", "#f472b6"]


def _load_kikico_logo_data_uri() -> str:
    logo_path = ASSETS_DIR / "kikico-logo.jpg"
    if not logo_path.exists():
        return ""
    encoded = base64.b64encode(logo_path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def render_kikico_brand_block() -> str:
    data_uri = _load_kikico_logo_data_uri()
    logo_html = (
        f'<img class="kikico-logo" src="{data_uri}" alt="Logomarca KIKICO" width="56" height="56" />'
        if data_uri
        else ""
    )
    return f"""
    <section class="kikico-brand" aria-label="Mini-mundo de KIKICO">
      {logo_html}
      <div class="kikico-links">
        <a class="kikico-link" href="https://kikico.com.br/" target="_blank" rel="noopener noreferrer">🌐 Site</a>
        <a class="kikico-link" href="https://www.youtube.com/@minimundodokikico" target="_blank" rel="noopener noreferrer">▶️ YouTube</a>
        <a class="kikico-link" href="https://www.instagram.com/minimundodokikico" target="_blank" rel="noopener noreferrer">📸 Instagram</a>
      </div>
      <p class="kikico-tagline">Feito por família, para famílias! Conheça e compartilhe!</p>
    </section>
    """


def _render_top_topics_section(
    analytics: Optional[DigestAnalytics],
    chart_title: str = "📊 Top Temas em Alta",
) -> str:
    if not analytics or not analytics.top_topics:
        return ""

    top = analytics.top_topics[:3]
    max_count = max(t.count for t in top) or 1

    svg_bars = []
    meta_cards = []

    for idx, t in enumerate(top):
        color = TOPIC_COLORS[idx % len(TOPIC_COLORS)]
        bar_pct = max(8.0, (t.count / max_count) * 100.0)
        rank_num = idx + 1
        name_esc = html.escape(t.name)
        y = idx * 54
        bar_w = round((bar_pct / 100.0) * 596.0, 1)

        svg_bars.append(
            f"""
            <g transform="translate(0, {y})">
              <text x="0" y="14" class="svg-label">#{rank_num} {name_esc}</text>
              <text x="596" y="14" text-anchor="end" class="svg-value">{t.count} publicações ({t.share_pct:.1f}%)</text>
              <rect x="0" y="22" width="596" height="16" rx="8" class="svg-track" />
              <rect x="0" y="22" width="{bar_w}" height="16" rx="8" fill="{color}" />
            </g>
            """
        )

        sources_str = ", ".join(html.escape(s) for s in t.top_sources[:3]) or "—"
        meta_cards.append(
            f"""
            <div class="topic-meta-card" style="border-top: 3px solid {color};">
              <div class="topic-meta-head">
                <span class="topic-rank" style="color: {color};">#{rank_num}</span>
                <strong>{name_esc}</strong>
                <span class="topic-share">{t.share_pct:.1f}%</span>
              </div>
              <div class="topic-meta-grid">
                <div><span>Volume</span><strong>{t.count} itens</strong></div>
                <div><span>Origem</span><strong>🌐 {t.global_count} · 🇧🇷 {t.br_count}</strong></div>
              </div>
              <div class="topic-meta-line"><span>Principais fontes:</span> {sources_str}</div>
            </div>
            """
        )

    svg_height = len(top) * 54 + 4
    return f"""
    <section class="panel analytics-panel">
      <div class="panel-head">
        <div>
          <h2>{html.escape(chart_title)}</h2>
          <p class="panel-sub">
            Metadados consolidados sobre <strong>{analytics.total_unique} publicações únicas</strong>
            ({analytics.total_raw} itens brutos coletados).
          </p>
        </div>
      </div>
      <div class="chart-wrap">
        <svg viewBox="0 0 600 {svg_height}" width="100%" role="img" aria-label="Gráfico dos principais temas">
          {''.join(svg_bars)}
        </svg>
      </div>
      <div class="topic-meta-list">
        {''.join(meta_cards)}
      </div>
    </section>
    """


def _render_hashtags_section(
    analytics: Optional[DigestAnalytics],
    hashtags_title: str = "🏷️ Principais Hashtags & Termos em Alta",
) -> str:
    if not analytics or not analytics.top_hashtags:
        return ""

    tags = analytics.top_hashtags[:6]
    max_cnt = max(h.count for h in tags) or 1

    bars = []
    for idx, h in enumerate(tags):
        color = HASHTAG_COLORS[idx % len(HASHTAG_COLORS)]
        y = idx * 36
        bar_w = round(max(10.0, (h.count / max_cnt) * 390.0), 1)
        tag_esc = html.escape(h.tag)
        bars.append(
            f"""
            <g transform="translate(0, {y})">
              <text x="0" y="18" class="svg-label">{tag_esc}</text>
              <rect x="150" y="6" width="390" height="16" rx="8" class="svg-track" />
              <rect x="150" y="6" width="{bar_w}" height="16" rx="8" fill="{color}" />
              <text x="596" y="18" text-anchor="end" class="svg-value">{h.count}x ({h.share_pct:.0f}%)</text>
            </g>
            """
        )

    svg_h = len(tags) * 36 + 6
    return f"""
    <section class="panel hashtags-panel">
      <div class="panel-head">
        <div>
          <h2>{html.escape(hashtags_title)}</h2>
          <p class="panel-sub">
            Termos e hashtags de maior recorrência — úteis para SEO social, legendas, anúncios e segmentação de campanhas.
          </p>
        </div>
      </div>
      <div class="chart-wrap">
        <svg viewBox="0 0 600 {svg_h}" width="100%" role="img" aria-label="Gráfico das principais hashtags">
          {''.join(bars)}
        </svg>
      </div>
    </section>
    """


def _render_insights_section(
    analytics: Optional[DigestAnalytics],
    insights_title: str = "💡 Insights Estratégicos & Oportunidades",
) -> str:
    if not analytics or not analytics.insights:
        return ""

    cards = []
    for ins in analytics.insights:
        cards.append(
            f"""
            <div class="insight-card">
              <span class="insight-badge">{html.escape(ins.badge)}</span>
              <h3>{html.escape(ins.title)}</h3>
              <p>{html.escape(ins.description)}</p>
            </div>
            """
        )

    return f"""
    <section class="panel insights-panel">
      <div class="panel-head">
        <div>
          <h2>{html.escape(insights_title)}</h2>
          <p class="panel-sub">
            Leitura executiva automática para pautas, captação de leads e reposicionamento de campanhas.
          </p>
        </div>
      </div>
      <div class="insights-grid">
        {''.join(cards)}
      </div>
    </section>
    """


def generate_offline_html(
    items: List[FeedItem],
    health: List[SourceHealth],
    date_br: datetime,
    output_path: Path,
    tz_name: str = "America/Sao_Paulo",
    analytics: Optional[DigestAnalytics] = None,
    profile: Optional[dict] = None,
) -> Path:
    prof = profile or {}
    radar_icon = prof.get("icon", "📈")
    radar_name = html.escape(prof.get("name", "Radar Diário"))
    radar_subtitle = html.escape(
        prof.get("subtitle", "Painel 100% offline • Curadoria automatizada com gráficos e insights")
    )
    header_gradient = prof.get(
        "accent_gradient", "linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)"
    )
    chart_title = prof.get("chart_title", "📊 Top Temas em Alta")
    hashtags_title = prof.get("hashtags_title", "🏷️ Principais Hashtags & Termos em Alta")
    insights_title = prof.get("insights_title", "💡 Insights Estratégicos & Oportunidades")
    storage_prefix = prof.get("id", "tn_dashdiario")

    tz = ZoneInfo(tz_name)
    date_str = date_br.strftime("%d/%m/%Y")
    iso_date = date_br.strftime("%Y-%m-%d")

    categories = sorted({it.category for it in items})
    count_br = sum(1 for it in items if it.region == "br")
    count_global = len(items) - count_br
    count_tags = len(analytics.top_hashtags) if analytics else 0

    topics_html = _render_top_topics_section(analytics, chart_title=chart_title)
    hashtags_html = _render_hashtags_section(analytics, hashtags_title=hashtags_title)
    insights_html = _render_insights_section(analytics, insights_title=insights_title)

    cards_html = []
    for it in items:
        local_dt = it.published_at.astimezone(tz).strftime("%d/%m %H:%M")
        title_esc = html.escape(it.title_pt or it.title)
        orig_title_esc = html.escape(it.title)
        summary_esc = html.escape(it.summary_pt or it.summary)
        source_esc = html.escape(it.source_name)
        cat_esc = html.escape(it.category)
        type_label = TYPE_LABELS.get(it.source_type, it.source_type)
        region_badge = "🇧🇷 Brasil" if it.region == "br" else "🌐 Global"
        link_esc = html.escape(it.link, quote=True)
        item_id_esc = html.escape(it.item_id, quote=True)

        orig_line = ""
        if it.lang != "pt" and it.title_pt and it.title_pt.strip().lower() != it.title.strip().lower():
            orig_line = f'<div class="orig-title">Original: {orig_title_esc}</div>'

        related_html = ""
        if it.related_sources:
            rel_links = " · ".join(
                f'<a href="{html.escape(r["link"], quote=True)}" target="_blank" rel="noopener noreferrer">'
                f'{html.escape(r["source"])}</a>'
                for r in it.related_sources
            )
            related_html = f'<div class="related">Também repercutiu em: {rel_links}</div>'

        hashtag_badges = "".join(
            f'<span class="badge topic-tag">{html.escape(tg)}</span>'
            for tg in it.hashtags[:3]
        )

        cards_html.append(
            f"""
            <article class="card" data-id="{item_id_esc}" data-category="{cat_esc}" data-type="{html.escape(it.source_type)}" data-region="{html.escape(it.region)}">
              <div class="meta">
                <span class="badge cat">{cat_esc}</span>
                <span class="badge type">{html.escape(type_label)}</span>
                <span class="badge region">{region_badge}</span>
                {hashtag_badges}
                <span class="time">{local_dt}</span>
              </div>
              <h3 class="card-title">
                <a href="{link_esc}" target="_blank" rel="noopener noreferrer">{title_esc}</a>
              </h3>
              {orig_line}
              <p class="summary">{summary_esc}</p>
              {related_html}
              <div class="card-footer">
                <span class="source">Fonte: <strong>{source_esc}</strong></span>
                <div class="actions">
                  <button class="read-btn" type="button" onclick="toggleRead('{item_id_esc}', this)">Marcar lido</button>
                  <a class="open-btn" href="{link_esc}" target="_blank" rel="noopener noreferrer">Abrir link ↗</a>
                </div>
              </div>
            </article>
            """
        )

    filter_buttons = ['<button class="pill active" data-filter="all">Todos</button>']
    for cat in categories:
        cat_e = html.escape(cat)
        filter_buttons.append(f'<button class="pill" data-filter="cat:{cat_e}">{cat_e}</button>')
    filter_buttons.append('<button class="pill" data-filter="region:br">🇧🇷 Brasil</button>')
    filter_buttons.append('<button class="pill" data-filter="region:global">🌐 Global</button>')

    ok_sources = sum(1 for h in health if h.status in ("ok", "empty"))
    err_sources = [h for h in health if h.status == "error"]
    skipped_sources = [h for h in health if h.status == "skipped"]

    health_rows = []
    for h in health:
        icon = {"ok": "🟢", "empty": "⚪", "skipped": "🟡", "error": "🔴"}.get(h.status, "⚪")
        detail = f"{h.items_found} itens" if h.status == "ok" else (h.error_message or "Sem novidades no período")
        health_rows.append(
            f"<li>{icon} <strong>{html.escape(h.name)}</strong> ({html.escape(h.source_type)}): {html.escape(detail)}</li>"
        )

    page = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{radar_name} — {date_str}</title>
  <style>
    :root {{
      --bg: #0b1020;
      --surface: #131b31;
      --surface-2: #18223d;
      --text: #edf2ff;
      --muted: #9aa7c7;
      --accent: #60a5fa;
      --accent-2: #a78bfa;
      --border: #253256;
      --badge-bg: #1e2a4a;
      --track: #1f2b4b;
      --read-opacity: 0.52;
    }}
    body.light {{
      --bg: #f4f6fb;
      --surface: #ffffff;
      --surface-2: #f8faff;
      --text: #111827;
      --muted: #5b6478;
      --accent: #2563eb;
      --accent-2: #7c3aed;
      --border: #dce3f0;
      --badge-bg: #eef2ff;
      --track: #e5eaf5;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
      padding: 16px;
    }}
    .container {{ max-width: 960px; margin: 0 auto; }}
    header {{
      background: {header_gradient};
      color: #fff;
      padding: 24px;
      border-radius: 16px;
      margin-bottom: 18px;
      box-shadow: 0 10px 28px rgba(0,0,0,0.22);
    }}
    .header-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }}
    h1 {{ margin: 0; font-size: 1.5rem; letter-spacing: -0.02em; }}
    h2 {{ margin: 0; font-size: 1.18rem; letter-spacing: -0.01em; }}
    .subtitle {{ margin: 6px 0 0; opacity: 0.92; font-size: 0.93rem; }}
    .theme-btn {{
      background: rgba(255,255,255,0.18);
      color: #fff;
      border: 1px solid rgba(255,255,255,0.3);
      border-radius: 999px;
      padding: 7px 14px;
      cursor: pointer;
      font-size: 0.85rem;
      font-weight: 600;
    }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 10px;
      margin-top: 16px;
    }}
    .stat {{
      background: rgba(255,255,255,0.14);
      padding: 10px 12px;
      border-radius: 10px;
      font-size: 0.84rem;
    }}
    .stat strong {{ display: block; font-size: 1.2rem; }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 20px;
      margin-bottom: 20px;
    }}
    .panel-head {{ margin-bottom: 14px; }}
    .panel-sub {{ margin: 4px 0 0; color: var(--muted); font-size: 0.88rem; }}
    .chart-wrap {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px 8px;
      margin-bottom: 14px;
    }}
    .svg-label {{ fill: var(--text); font-size: 12.5px; font-weight: 600; }}
    .svg-value {{ fill: var(--muted); font-size: 11.5px; font-weight: 600; }}
    .svg-track {{ fill: var(--track); }}
    .topic-meta-list {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 12px;
    }}
    .topic-meta-card {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px 14px;
      font-size: 0.84rem;
    }}
    .topic-meta-head {{ display: flex; align-items: center; gap: 7px; margin-bottom: 8px; }}
    .topic-rank {{ font-weight: 800; font-size: 0.95rem; }}
    .topic-share {{
      margin-left: auto;
      background: var(--badge-bg);
      color: var(--accent);
      padding: 2px 8px;
      border-radius: 999px;
      font-weight: 700;
      font-size: 0.78rem;
    }}
    .topic-meta-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-bottom: 8px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }}
    .topic-meta-grid span {{ display: block; color: var(--muted); font-size: 0.74rem; }}
    .topic-meta-line {{ color: var(--muted); font-size: 0.8rem; margin-top: 3px; }}
    .topic-meta-line span {{ color: var(--text); font-weight: 600; }}
    .insights-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 12px;
    }}
    .insight-card {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent-2);
      border-radius: 12px;
      padding: 14px;
    }}
    .insight-badge {{
      display: inline-block;
      background: var(--badge-bg);
      color: var(--accent);
      font-size: 0.75rem;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 999px;
      margin-bottom: 8px;
    }}
    .insight-card h3 {{ margin: 0 0 6px; font-size: 0.96rem; line-height: 1.35; }}
    .insight-card p {{ margin: 0; font-size: 0.85rem; color: var(--muted); }}
    .section-divider {{ margin: 22px 0 12px; }}
    .controls {{ display: flex; flex-direction: column; gap: 10px; margin-bottom: 16px; }}
    #search {{
      width: 100%;
      padding: 11px 14px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-size: 0.95rem;
      outline: none;
    }}
    #search:focus {{ border-color: var(--accent); }}
    .pills {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .pill {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 6px 13px;
      font-size: 0.83rem;
      cursor: pointer;
    }}
    .pill.active {{
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
      font-weight: 600;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px;
      margin-bottom: 14px;
      transition: opacity 0.2s, border-color 0.2s;
    }}
    .card:hover {{ border-color: var(--accent); }}
    .card.is-read {{ opacity: var(--read-opacity); }}
    .meta {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 7px;
      margin-bottom: 8px;
      font-size: 0.78rem;
    }}
    .badge {{
      background: var(--badge-bg);
      color: var(--accent);
      padding: 3px 9px;
      border-radius: 999px;
      font-weight: 600;
    }}
    .badge.type {{ color: var(--accent-2); }}
    .badge.region {{ color: var(--muted); }}
    .badge.topic-tag {{ color: var(--muted); font-weight: 500; }}
    .time {{ margin-left: auto; color: var(--muted); }}
    .card-title {{ margin: 0 0 6px; font-size: 1.06rem; line-height: 1.35; }}
    .card-title a {{ color: var(--text); text-decoration: none; }}
    .card-title a:hover {{ color: var(--accent); text-decoration: underline; }}
    .orig-title {{ font-size: 0.8rem; color: var(--muted); margin-bottom: 8px; font-style: italic; }}
    .summary {{ margin: 0 0 12px; color: var(--text); opacity: 0.92; font-size: 0.92rem; }}
    .related {{
      font-size: 0.83rem;
      color: var(--muted);
      margin-bottom: 12px;
      padding: 8px 10px;
      background: var(--badge-bg);
      border-radius: 8px;
    }}
    .related a {{ color: var(--accent); text-decoration: none; }}
    .card-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      border-top: 1px solid var(--border);
      padding-top: 10px;
      font-size: 0.84rem;
    }}
    .source {{ color: var(--muted); }}
    .actions {{ display: flex; gap: 8px; align-items: center; }}
    .read-btn {{
      background: transparent;
      color: var(--muted);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 5px 10px;
      cursor: pointer;
      font-size: 0.8rem;
    }}
    .open-btn {{
      background: var(--accent);
      color: #fff;
      text-decoration: none;
      border-radius: 8px;
      padding: 6px 12px;
      font-weight: 600;
      font-size: 0.82rem;
    }}
    details.health {{
      margin-top: 24px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      font-size: 0.85rem;
      color: var(--muted);
    }}
    details.health summary {{ cursor: pointer; font-weight: 600; color: var(--text); }}
    details.health ul {{ padding-left: 18px; margin: 10px 0 0; }}
    details.health li {{ margin-bottom: 4px; }}
    footer {{ text-align: center; color: var(--muted); font-size: 0.8rem; margin: 22px 0 10px; }}
    .kikico-brand {{
      margin-top: 24px;
      padding: 16px 18px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      text-align: center;
    }}
    .kikico-logo {{
      width: 56px;
      height: 56px;
      border-radius: 14px;
      object-fit: cover;
      border: 1px solid var(--border);
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
    }}
    .kikico-links {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; }}
    .kikico-link {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 5px 12px;
      border-radius: 999px;
      background: var(--badge-bg);
      color: var(--accent);
      border: 1px solid var(--border);
      text-decoration: none;
      font-size: 0.82rem;
      font-weight: 600;
    }}
    .kikico-link:hover {{ filter: brightness(1.08); text-decoration: underline; }}
    .kikico-tagline {{ margin: 0; font-size: 0.86rem; font-weight: 600; color: var(--text); }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="header-top">
        <div>
          <h1>{radar_icon} {radar_name} — {date_str}</h1>
          <p class="subtitle">{radar_subtitle}</p>
        </div>
        <button class="theme-btn" type="button" onclick="toggleTheme()">🌗 Alternar Tema</button>
      </div>
      <div class="stats">
        <div class="stat"><strong>{len(items)}</strong>Destaques no Feed</div>
        <div class="stat"><strong>{analytics.total_unique if analytics else len(items)}</strong>Itens Analisados</div>
        <div class="stat"><strong>{count_global} / {count_br}</strong>Global / Brasil</div>
        <div class="stat"><strong>{count_tags}</strong>Hashtags em Alta</div>
      </div>
    </header>

    {topics_html}
    {hashtags_html}
    {insights_html}

    <div class="section-divider">
      <h2>📰 Principais Notícias &amp; Conteúdos Curados</h2>
    </div>

    <div class="controls">
      <input id="search" type="search" placeholder="🔎 Buscar por título, resumo, fonte ou hashtag..." oninput="applyFilters()" />
      <div class="pills">{''.join(filter_buttons)}</div>
    </div>

    <main id="feed">
      {''.join(cards_html)}
    </main>

    <details class="health">
      <summary>🩺 Saúde das fontes ({ok_sources} ativas · {len(err_sources)} com erro · {len(skipped_sources)} opcionais)</summary>
      <ul>{''.join(health_rows)}</ul>
    </details>

    {render_kikico_brand_block()}

    <footer>
      Gerado automaticamente pelo TN_dashdiario_bot em {date_br.strftime("%d/%m/%Y %H:%M")} ({tz_name}) • Arquivo 100% offline.
    </footer>
  </div>

  <script>
    const STORAGE_KEY = "{storage_prefix}_read_{iso_date}";
    let activeFilter = "all";

    function loadReadState() {{
      try {{
        const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
        saved.forEach(id => {{
          const card = document.querySelector(`.card[data-id="${{id}}"]`);
          if (card) {{
            card.classList.add("is-read");
            const btn = card.querySelector(".read-btn");
            if (btn) btn.textContent = "Lido ✓";
          }}
        }});
      }} catch (e) {{}}
    }}

    function toggleRead(id, btn) {{
      const card = document.querySelector(`.card[data-id="${{id}}"]`);
      if (!card) return;
      const isRead = card.classList.toggle("is-read");
      btn.textContent = isRead ? "Lido ✓" : "Marcar lido";
      try {{
        const current = new Set(JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"));
        if (isRead) current.add(id); else current.delete(id);
        localStorage.setItem(STORAGE_KEY, JSON.stringify([...current]));
      }} catch (e) {{}}
    }}

    function toggleTheme() {{
      document.body.classList.toggle("light");
      try {{
        localStorage.setItem("{storage_prefix}_theme", document.body.classList.contains("light") ? "light" : "dark");
      }} catch (e) {{}}
    }}

    function applyFilters() {{
      const q = (document.getElementById("search").value || "").toLowerCase().trim();
      document.querySelectorAll("#feed .card").forEach(card => {{
        const text = card.innerText.toLowerCase();
        const cat = card.dataset.category;
        const reg = card.dataset.region;
        let ok = true;
        if (activeFilter.startsWith("cat:")) ok = (cat === activeFilter.slice(4));
        else if (activeFilter.startsWith("region:")) ok = (reg === activeFilter.slice(7));
        if (ok && q) ok = text.includes(q);
        card.style.display = ok ? "" : "none";
      }});
    }}

    document.querySelectorAll(".pill").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".pill").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeFilter = btn.dataset.filter;
        applyFilters();
      }});
    }});

    try {{
      if (localStorage.getItem("{storage_prefix}_theme") === "light") document.body.classList.add("light");
    }} catch (e) {{}}
    loadReadState();
  </script>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(page, encoding="utf-8")
    return output_path
