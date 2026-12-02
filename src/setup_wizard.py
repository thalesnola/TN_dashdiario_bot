"""
Mini-Questionário Interativo de Configuração — TN_dashdiario_bot

Permite criar um novo `config/radar.yaml` e o workflow do GitHub Actions
respondendo a perguntas simples no terminal:
  - Área / nicho pretendido
  - Fontes informadas manualmente OU prospecção automática via Google News RSS
  - Periodicidade: diária, semanal, quinzenal ou mensal + horário específico (Brasília)
  - Modo de execução: local (máquina própria) ou GitHub Actions (nuvem gratuita)

Uso:
  python -m src.setup_wizard
"""

import re
import urllib.parse
from pathlib import Path
from typing import Dict, List

import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent


def _brt_to_utc_hour(hour_brt: int) -> int:
    return (hour_brt + 3) % 24


def _build_cron(period: str, hour_brt: int, minute: int = 0) -> str:
    h_utc = _brt_to_utc_hour(hour_brt)
    if period == "diario":
        return f"{minute} {h_utc} * * *"
    if period == "semanal":
        return f"{minute} {h_utc} * * 1"  # Toda segunda-feira
    if period == "quinzenal":
        return f"{minute} {h_utc} 1,15 * *"  # Dias 1 e 15 de cada mês
    return f"{minute} {h_utc} 1 * *"  # Mensal: dia 1 de cada mês


def _lookback_for_period(period: str) -> int:
    return {"diario": 36, "semanal": 192, "quinzenal": 384, "mensal": 744}.get(period, 36)


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", text.lower()).strip("_")
    return slug[:32] or "meu_radar"


def _auto_prospect_sources(niche: str, keywords: List[str]) -> List[Dict]:
    q_br = urllib.parse.quote_plus(f"{niche} when:7d")
    q_en = urllib.parse.quote_plus(f"{niche} trends when:7d")
    sources = [
        {
            "name": f"Google News BR — {niche}",
            "type": "news",
            "lang": "pt",
            "region": "br",
            "category_hint": "Brasil",
            "priority": 10,
            "url": f"https://news.google.com/rss/search?q={q_br}&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        },
        {
            "name": f"Google News Global — {niche}",
            "type": "news",
            "lang": "en",
            "region": "global",
            "category_hint": "Global",
            "priority": 9,
            "url": f"https://news.google.com/rss/search?q={q_en}&hl=en-US&gl=US&ceid=US:en",
        },
    ]
    for kw in keywords[:3]:
        q_kw = urllib.parse.quote_plus(f'"{kw}" when:7d')
        sources.append(
            {
                "name": f"Google News BR — {kw.title()}",
                "type": "news",
                "lang": "pt",
                "region": "br",
                "category_hint": kw.title(),
                "priority": 8,
                "url": f"https://news.google.com/rss/search?q={q_kw}&hl=pt-BR&gl=BR&ceid=BR:pt-419",
            }
        )
    return sources


def run_wizard() -> int:
    print("=" * 68)
    print("  TN_dashdiario_bot — Mini-Questionário de Criação do Seu Radar")
    print("=" * 68)

    niche = input("\n1) Qual é a área/nicho do seu dashboard? (ex: Algoritmo e Retenção em Redes Sociais): ").strip()
    if not niche:
        niche = "Algoritmo e Retenção em Redes Sociais"

    kw_raw = input("2) Liste de 3 a 6 palavras-chave principais separadas por vírgula: ").strip()
    keywords = [k.strip() for k in kw_raw.split(",") if k.strip()] or [niche.lower(), "tendências", "estratégia"]

    print("\n3) Como deseja escolher as fontes de notícias?")
    print("   [1] Quero que o assistente prospecte fontes abertas automaticamente (Google News RSS)")
    print("   [2] Quero informar minhas próprias URLs de RSS/Atom")
    src_mode = input("   Escolha (1 ou 2) [1]: ").strip() or "1"

    sources: List[Dict] = []
    if src_mode == "2":
        print("   Digite as URLs de RSS (uma por linha). Pressione ENTER em branco para finalizar:")
        idx = 1
        while True:
            u = input(f"   URL #{idx}: ").strip()
            if not u:
                break
            sources.append(
                {
                    "name": f"Fonte Personalizada #{idx}",
                    "type": "news",
                    "lang": "pt",
                    "region": "br",
                    "category_hint": "Destaques",
                    "priority": 9,
                    "url": u,
                }
            )
            idx += 1
    if not sources:
        sources = _auto_prospect_sources(niche, keywords)

    print("\n4) Qual periodicidade você prefere?")
    print("   [1] Diária   [2] Semanal   [3] Quinzenal   [4] Mensal")
    p_choice = input("   Escolha (1-4) [1]: ").strip() or "1"
    period = {"1": "diario", "2": "semanal", "3": "quinzenal", "4": "mensal"}.get(p_choice, "diario")

    hour_raw = input("5) Qual horário de envio (horário de Brasília, 0-23)? [7]: ").strip() or "7"
    try:
        hour_brt = max(0, min(23, int(hour_raw)))
    except ValueError:
        hour_brt = 7

    print("\n6) Onde pretende executar a automação?")
    print("   [1] GitHub Actions (100% na nuvem, gratuito)")
    print("   [2] Local na minha máquina (Agendador do Windows ou cron)")
    exec_mode = input("   Escolha (1 ou 2) [1]: ").strip() or "1"

    slug = _slugify(niche)
    taxonomy = {
        f"{kw.title()}": [kw.lower()] for kw in keywords[:4]
    }
    config = {
        "profile": {
            "id": slug,
            "icon": "📈",
            "name": f"Radar — {niche}",
            "subtitle": f"Curadoria automatizada sobre {niche} (BR & Mundo)",
            "scope_label": "Brasil & Mundo",
            "period_label": period,
            "file_prefix": f"radar-{slug.replace('_', '-')}",
            "seen_file": f"data/seen_{slug}.json",
            "accent_gradient": "linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)",
            "chart_title": f"📊 Top Temas — {niche}",
            "hashtags_title": "🏷️ Principais Hashtags & Termos em Alta",
            "insights_title": "💡 Insights Estratégicos & Oportunidades",
            "podcast_show_name": f"Radar {niche}",
            "podcast_intro_scope": f"sobre {niche} no Brasil e no mundo",
            "podcast_mid_comment": "Acompanhe os dados estruturados para transformar tendências em campanhas e geração de leads.",
            "podcast_performer": "Antônio & Francisca (TN Dash Diário)",
        },
        "settings": {
            "lookback_hours": _lookback_for_period(period),
            "max_items_per_source": 5,
            "max_total_items": 20,
            "max_podcast_highlights": 6,
            "min_items_to_send": 1,
            "timezone": "America/Sao_Paulo",
            "archive_enabled": True,
        },
        "keywords": keywords,
        "topic_taxonomy": taxonomy,
        "sources": sources,
        "advanced_sources": {
            "youtube_api": {"enabled": False, "queries": [niche], "max_results_per_query": 5, "region_code": "BR"},
            "meta_api": {"enabled": False, "hashtags": [slug.replace("_", "")], "max_results_per_hashtag": 5},
        },
    }

    cfg_path = ROOT_DIR / "config" / "radar.yaml"
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"\n[OK] Configuração salva em: {cfg_path}")

    cron_expr = _build_cron(period, hour_brt)
    if exec_mode == "1":
        print(f"[INFO] Cron sugerido para GitHub Actions ({period}, {hour_brt:02d}:00 BRT): '{cron_expr}'")
        print("       Atualize a linha cron em .github/workflows/radar_schedule.yml com essa expressão.")
    else:
        print(f"[INFO] Para agendar localmente no Windows ({hour_brt:02d}:00 BRT), execute:")
        print(f'       .\\scripts\\agendar_windows.ps1 -Hora "{hour_brt:02d}:00" -Periodicidade "{period}"')

    print("\nPróximo passo: teste localmente sem enviar nada com DRY_RUN=true python -m src.main")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_wizard())
