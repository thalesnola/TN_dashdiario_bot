"""
Consolidador de Dados Estruturados (Mensal ou Anual) — TN_dashdiario_bot

Agrupa os dados estruturados salvos em `data/archive/YYYY-MM.jsonl` para gerar:
  1) Relatório HTML Executivo consolidado (temas líderes, evolução por mês,
     principais hashtags, fontes mais fortes e recomendações de marketing/leads/reposicionamento);
  2) CSV consolidado pronto para Excel, Google Sheets, Looker Studio ou Power BI.

Uso:
  python -m src.consolidator --period 2026-12     # Consolidado mensal
  python -m src.consolidator --period 2026        # Consolidado anual
"""

import argparse
import csv
import html
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import List

from .html_gen import render_kikico_brand_block

ROOT_DIR = Path(__file__).resolve().parent.parent
ARCHIVE_DIR = ROOT_DIR / "data" / "archive"
OUTPUT_DIR = ROOT_DIR / "output"


def load_records(period: str, archive_dir: Path = ARCHIVE_DIR) -> List[dict]:
    records: List[dict] = []
    if len(period) == 7:  # YYYY-MM
        files = [archive_dir / f"{period}.jsonl"]
    elif len(period) == 4:  # YYYY
        files = sorted(archive_dir.glob(f"{period}-*.jsonl"))
    else:
        raise ValueError("Use --period no formato YYYY-MM (mensal) ou YYYY (anual).")

    seen_ids = set()
    for fp in files:
        if not fp.exists():
            continue
        for line in fp.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            rid = rec.get("item_id")
            if rid and rid in seen_ids:
                continue
            if rid:
                seen_ids.add(rid)
            records.append(rec)
    return records


def export_consolidated_csv(records: List[dict], csv_path: Path) -> Path:
    fields = [
        "run_date", "radar_id", "published_at", "title_pt", "source_name",
        "region", "category", "topics", "hashtags", "score", "related_count", "link",
    ]
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in records:
            writer.writerow(
                {
                    "run_date": r.get("run_date", ""),
                    "radar_id": r.get("radar_id", ""),
                    "published_at": r.get("published_at", ""),
                    "title_pt": r.get("title_pt", ""),
                    "source_name": r.get("source_name", ""),
                    "region": r.get("region", ""),
                    "category": r.get("category", ""),
                    "topics": " | ".join(r.get("topics", [])),
                    "hashtags": " ".join(r.get("hashtags", [])),
                    "score": r.get("score", 0),
                    "related_count": r.get("related_count", 0),
                    "link": r.get("link", ""),
                }
            )
    return csv_path


def generate_consolidated_html(records: List[dict], period: str, html_path: Path) -> Path:
    total = len(records)
    topic_counter: Counter = Counter()
    hashtag_counter: Counter = Counter()
    source_counter: Counter = Counter()
    month_counter: Counter = Counter()

    for r in records:
        for t in r.get("topics", []):
            topic_counter[t] += 1
        for h in set(r.get("hashtags", [])):
            hashtag_counter[h] += 1
        source_counter[r.get("source_name", "Fonte")] += 1
        month_counter[str(r.get("run_date", ""))[:7] or period[:7]] += 1

    top_topics = topic_counter.most_common(5)
    top_tags = hashtag_counter.most_common(8)
    top_sources = source_counter.most_common(6)
    top_items = sorted(records, key=lambda x: float(x.get("score", 0)), reverse=True)[:12]

    max_topic = top_topics[0][1] if top_topics else 1
    topic_bars = []
    colors = ["#60a5fa", "#a78bfa", "#34d399", "#fbbf24", "#f472b6"]
    for idx, (name, cnt) in enumerate(top_topics):
        y = idx * 44
        pct = (cnt / total * 100.0) if total else 0.0
        w = round(max(12.0, (cnt / max_topic) * 580.0), 1)
        topic_bars.append(
            f"""
            <g transform="translate(0, {y})">
              <text x="0" y="14" fill="#edf2ff" font-size="12.5" font-weight="600">#{idx+1} {html.escape(name)}</text>
              <text x="580" y="14" text-anchor="end" fill="#9aa7c7" font-size="11.5">{cnt} itens ({pct:.1f}%)</text>
              <rect x="0" y="21" width="580" height="14" rx="7" fill="#1f2b4b" />
              <rect x="0" y="21" width="{w}" height="14" rx="7" fill="{colors[idx % len(colors)]}" />
            </g>
            """
        )

    tags_pills = "".join(
        f'<span class="tag-pill">{html.escape(tag)} <strong>{cnt}x</strong></span>'
        for tag, cnt in top_tags
    )

    leader_topic = top_topics[0][0] if top_topics else "Tendências Gerais"
    second_topic = top_topics[1][0] if len(top_topics) > 1 else leader_topic
    top3_tags_str = ", ".join(t for t, _ in top_tags[:3]) or "#Tendencias"

    top_rows = []
    for it in top_items:
        top_rows.append(
            f"""
            <li>
              <a href="{html.escape(it.get('link', '#'), quote=True)}" target="_blank" rel="noopener noreferrer">
                {html.escape(it.get('title_pt', ''))}
              </a>
              <span class="muted"> — {html.escape(it.get('source_name', ''))} ({html.escape(it.get('run_date', ''))})</span>
            </li>
            """
        )

    period_label = f"Consolidado Anual ({period})" if len(period) == 4 else f"Consolidado Mensal ({period})"

    doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Relatório Estratégico — {html.escape(period_label)}</title>
  <style>
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:#0b1020; color:#edf2ff; padding:20px; line-height:1.55; }}
    .wrap {{ max-width:960px; margin:0 auto; }}
    header {{ background:linear-gradient(135deg,#1d4ed8 0%,#7c3aed 100%); padding:26px; border-radius:16px; margin-bottom:20px; }}
    header h1 {{ margin:0; font-size:1.55rem; }}
    header p {{ margin:6px 0 0; opacity:0.92; }}
    .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:10px; margin-top:16px; }}
    .kpi {{ background:rgba(255,255,255,0.14); padding:10px 12px; border-radius:10px; font-size:0.85rem; }}
    .kpi strong {{ display:block; font-size:1.25rem; }}
    .panel {{ background:#131b31; border:1px solid #253256; border-radius:16px; padding:20px; margin-bottom:18px; }}
    h2 {{ margin:0 0 12px; font-size:1.15rem; }}
    .tags {{ display:flex; flex-wrap:wrap; gap:8px; }}
    .tag-pill {{ background:#1e2a4a; color:#60a5fa; border:1px solid #253256; padding:5px 11px; border-radius:999px; font-size:0.83rem; }}
    .strat-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:12px; }}
    .strat {{ background:#18223d; border:1px solid #253256; border-left:3px solid #34d399; border-radius:12px; padding:14px; font-size:0.88rem; }}
    .strat h3 {{ margin:0 0 6px; font-size:0.96rem; }}
    ul.top-list {{ padding-left:18px; margin:0; }}
    ul.top-list li {{ margin-bottom:8px; }}
    ul.top-list a {{ color:#60a5fa; text-decoration:none; font-weight:600; }}
    .muted {{ color:#9aa7c7; font-size:0.84rem; }}
    .kikico-brand {{ margin-top:24px; padding:16px 18px; background:#131b31; border:1px solid #253256; border-radius:14px; display:flex; flex-direction:column; align-items:center; gap:10px; text-align:center; }}
    .kikico-logo {{ width:56px; height:56px; border-radius:14px; object-fit:cover; border:1px solid #253256; }}
    .kikico-links {{ display:flex; flex-wrap:wrap; justify-content:center; gap:8px; }}
    .kikico-link {{ padding:5px 12px; border-radius:999px; background:#1e2a4a; color:#60a5fa; border:1px solid #253256; text-decoration:none; font-size:0.82rem; font-weight:600; }}
    .kikico-tagline {{ margin:0; font-size:0.86rem; font-weight:600; }}
    footer {{ text-align:center; color:#9aa7c7; font-size:0.8rem; margin-top:18px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>📊 {html.escape(period_label)} — Inteligência &amp; Estratégia</h1>
      <p>Base estruturada consolidada para planejamento de campanhas, geração de leads e reposicionamento.</p>
      <div class="kpis">
        <div class="kpi"><strong>{total}</strong>Itens Estruturados</div>
        <div class="kpi"><strong>{len(topic_counter)}</strong>Temas Mapeados</div>
        <div class="kpi"><strong>{len(hashtag_counter)}</strong>Hashtags Rastreadas</div>
        <div class="kpi"><strong>{len(source_counter)}</strong>Fontes Ativas</div>
      </div>
    </header>

    <section class="panel">
      <h2>🏆 Temas Dominantes no Período</h2>
      <svg viewBox="0 0 580 {max(1, len(top_topics)) * 44 + 6}" width="100%">{''.join(topic_bars)}</svg>
    </section>

    <section class="panel">
      <h2>🏷️ Principais Hashtags &amp; Termos Consolidados</h2>
      <div class="tags">{tags_pills or '<span class="muted">Sem hashtags no período.</span>'}</div>
    </section>

    <section class="panel">
      <h2>🎯 Subsídios para Campanhas, Leads e Reposicionamento</h2>
      <div class="strat-grid">
        <div class="strat">
          <h3>📣 Campanhas de Redes Sociais / Institucionais</h3>
          <p>Priorize criativos e séries editoriais em <strong>{html.escape(leader_topic)}</strong> e <strong>{html.escape(second_topic)}</strong>, que concentraram o maior interesse no período.</p>
        </div>
        <div class="strat">
          <h3>🧲 Geração de Leads &amp; Oferta</h3>
          <p>Crie iscas digitais, webinars ou diagnósticos gratuitos ancorados nos termos <strong>{html.escape(top3_tags_str)}</strong> para atrair público qualificado.</p>
        </div>
        <div class="strat">
          <h3>🧭 Reposicionamento Estratégico</h3>
          <p>Cruze o CSV consolidado com suas métricas internas de conversão para identificar lacunas de discurso e oportunidades ainda pouco exploradas pela concorrência.</p>
        </div>
      </div>
    </section>

    <section class="panel">
      <h2>🔥 Top 12 Conteúdos de Maior Relevância no Período</h2>
      <ul class="top-list">{''.join(top_rows)}</ul>
    </section>

    {render_kikico_brand_block()}
    <footer>Gerado em {datetime.now().strftime("%d/%m/%Y %H:%M")} pelo TN_dashdiario_bot (Consolidador Estruturado).</footer>
  </div>
</body>
</html>
"""
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(doc, encoding="utf-8")
    return html_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Consolidador Mensal/Anual do TN_dashdiario_bot")
    parser.add_argument(
        "--period",
        required=True,
        help="Período no formato YYYY-MM (mensal) ou YYYY (anual). Ex: 2026-12 ou 2026",
    )
    args = parser.parse_args()

    records = load_records(args.period)
    if not records:
        print(f"[Consolidator] Nenhum dado estruturado encontrado em {ARCHIVE_DIR} para '{args.period}'.")
        return 1

    csv_out = OUTPUT_DIR / f"consolidado-{args.period}.csv"
    html_out = OUTPUT_DIR / f"consolidado-{args.period}.html"
    export_consolidated_csv(records, csv_out)
    generate_consolidated_html(records, args.period, html_out)
    print(f"[Consolidator] {len(records)} registros consolidados com sucesso!")
    print(f"  -> CSV : {csv_out}")
    print(f"  -> HTML: {html_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
