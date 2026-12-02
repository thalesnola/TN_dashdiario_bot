"""
Gera os arquivos de demonstração com dados 100% fictícios no nicho:
  "Algoritmo e Retenção em Redes Sociais"

Produz:
  - docs/demo/demo-algoritmo-retencao.html  (Dashboard HTML 100% offline com gráficos, hashtags, insights e selo KIKICO)
  - docs/demo/podcast-preview.mp3           (Trecho inicial real de ~25-30s do podcast com 2 vozes neurais PT-BR)
"""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.html_gen import generate_offline_html
from src.models import FeedItem, SourceHealth
from src.podcast_gen import VOICE_HOST_A, VOICE_HOST_B, generate_podcast_mp3
from src.processor import build_analytics


def main() -> int:
    tz = ZoneInfo("America/Sao_Paulo")
    now_br = datetime(2026, 12, 2, 7, 0, tzinfo=tz)
    base_utc = now_br.astimezone(timezone.utc)

    profile = {
        "id": "demo_algoritmo_retencao",
        "icon": "📈",
        "name": "Radar — Algoritmo & Retenção em Redes Sociais (DEMO)",
        "subtitle": "Dados fictícios de demonstração • Curadoria automatizada com gráficos, hashtags e insights (BR & Mundo)",
        "accent_gradient": "linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)",
        "chart_title": "📊 Top 3 Temas em Alta — Algoritmo & Retenção",
        "hashtags_title": "🏷️ Principais Hashtags & Termos em Alta",
        "insights_title": "💡 Insights Estratégicos & Oportunidades",
    }

    items = [
        FeedItem(
            item_id="demo01",
            title="Instagram expande peso do tempo de retenção nos primeiros 3 segundos e envios por DM no alcance de Reels",
            title_pt="Instagram expande peso do tempo de retenção nos primeiros 3 segundos e envios por DM no alcance de Reels",
            link="https://exemplo.org/instagram-retencao-reels-dm",
            summary="Análise de 120 mil vídeos curtos aponta que retenção inicial acima de 72% e compartilhamentos privados multiplicam o alcance fora da base em até 3,4x.",
            summary_pt="Análise de 120 mil vídeos curtos aponta que retenção inicial acima de 72% e compartilhamentos privados multiplicam o alcance fora da base em até 3,4x.",
            source_name="Observatório Social BR (Demo)",
            source_type="news",
            lang="pt",
            region="br",
            category="Algoritmos",
            priority=10,
            published_at=base_utc - timedelta(hours=3),
            related_sources=[
                {"source": "Creator Pulse Global (Demo)", "title": "Reels DM shares study", "link": "https://exemplo.org/creator-pulse-reels"},
                {"source": "Mídia & Dados (Demo)", "title": "Envios por DM superam curtidas", "link": "https://exemplo.org/midia-dados-dm"},
            ],
            score=16.5,
            topics=["Algoritmos & Distribuição Orgânica", "Retenção, Ganchos & Watch Time"],
            hashtags=["#Retencao", "#AlgoritmoInstagram", "#Reels"],
        ),
        FeedItem(
            item_id="demo02",
            title="YouTube Shorts tests dynamic hook scoring and rewards loop-friendly endings for higher average view duration",
            title_pt="YouTube Shorts testa pontuação dinâmica de gancho e premia finais em loop que elevam o tempo médio de exibição",
            link="https://exemplo.org/youtube-shorts-hook-loop",
            summary="Criadores que eliminam introduções longas e conectam o último segundo ao gancho inicial registraram salto médio de 18% na retenção total.",
            summary_pt="Criadores que eliminam introduções longas e conectam o último segundo ao gancho inicial registraram salto médio de 18% na retenção total.",
            source_name="Creator Metrics Lab (Demo)",
            source_type="youtube",
            lang="en",
            region="global",
            category="YouTube & Shorts",
            priority=9,
            published_at=base_utc - timedelta(hours=5),
            related_sources=[
                {"source": "Video Growth Weekly (Demo)", "title": "Loop endings on Shorts", "link": "https://exemplo.org/video-growth-shorts"},
            ],
            score=14.8,
            topics=["Retenção, Ganchos & Watch Time", "Vídeos Curtos (Reels, Shorts & TikTok)"],
            hashtags=["#YouTubeShorts", "#WatchTime", "#Retencao"],
        ),
        FeedItem(
            item_id="demo03",
            title="TikTok reforça SEO social na busca interna: legendas estruturadas e fala clara aumentam descoberta orgânica",
            title_pt="TikTok reforça SEO social na busca interna: legendas estruturadas e fala clara aumentam descoberta orgânica",
            link="https://exemplo.org/tiktok-seo-social-busca",
            summary="Vídeos que citam a palavra-chave nos primeiros 5 segundos e reforçam o termo no texto na tela mantêm cauda longa de visualizações por semanas.",
            summary_pt="Vídeos que citam a palavra-chave nos primeiros 5 segundos e reforçam o termo no texto na tela mantêm cauda longa de visualizações por semanas.",
            source_name="Radar TikTok & Trends (Demo)",
            source_type="news",
            lang="pt",
            region="br",
            category="TikTok & Tendências",
            priority=9,
            published_at=base_utc - timedelta(hours=7),
            score=13.4,
            topics=["Algoritmos & Distribuição Orgânica", "Vídeos Curtos (Reels, Shorts & TikTok)"],
            hashtags=["#TikTokSEO", "#Algoritmo", "#AlcanceOrganico"],
        ),
        FeedItem(
            item_id="demo04",
            title="Carrosséis educativos com narrativa em 7 quadros voltam a liderar salvamentos e geração de leads B2B",
            title_pt="Carrosséis educativos com narrativa em 7 quadros voltam a liderar salvamentos e geração de leads B2B",
            link="https://exemplo.org/carrosseis-salvamentos-leads",
            summary="Estudo comparativo mostra que carrosséis com promessa específica na capa e checklist final convertem 2,1x mais cliques para listas e canais.",
            summary_pt="Estudo comparativo mostra que carrosséis com promessa específica na capa e checklist final convertem 2,1x mais cliques para listas e canais.",
            source_name="Estratégia Digital Hoje (Demo)",
            source_type="news",
            lang="pt",
            region="br",
            category="Estratégia & Leads",
            priority=8,
            published_at=base_utc - timedelta(hours=10),
            score=12.1,
            topics=["Monetização, Leads & Creator Economy", "Retenção, Ganchos & Watch Time"],
            hashtags=["#GeracaoDeLeads", "#Retencao", "#Reels"],
        ),
        FeedItem(
            item_id="demo05",
            title="How brands reposition social campaigns using quarterly hashtag & retention benchmarks",
            title_pt="Como marcas reposicionam campanhas sociais usando benchmarks trimestrais de hashtags e retenção",
            link="https://exemplo.org/brands-reposition-benchmarks",
            summary="Equipes de marketing que consolidam dados semanais em relatórios mensais reduzem o custo por lead em 27% ao ajustar criativos antes da saturação.",
            summary_pt="Equipes de marketing que consolidam dados semanais em relatórios mensais reduzem o custo por lead em 27% ao ajustar criativos antes da saturação.",
            source_name="Marketing Data Review (Demo)",
            source_type="podcast",
            lang="en",
            region="global",
            category="Estratégia & Leads",
            priority=8,
            published_at=base_utc - timedelta(hours=12),
            score=11.6,
            topics=["Monetização, Leads & Creator Economy", "Algoritmos & Distribuição Orgânica"],
            hashtags=["#MarketingDigital", "#GeracaoDeLeads", "#Algoritmo"],
        ),
        FeedItem(
            item_id="demo06",
            title="Testes A/B de thumbnails e ganchos visuais com IA elevam CTR médio em 24% no YouTube",
            title_pt="Testes A/B de thumbnails e ganchos visuais com IA elevam CTR médio em 24% no YouTube",
            link="https://exemplo.org/ab-test-thumbnails-ctr",
            summary="Canais de médio porte combinam contraste alto, rosto expressivo e no máximo 3 palavras na capa para vencer a fadiga do feed inicial.",
            summary_pt="Canais de médio porte combinam contraste alto, rosto expressivo e no máximo 3 palavras na capa para vencer a fadiga do feed inicial.",
            source_name="YouTube Growth Brasil (Demo)",
            source_type="youtube",
            lang="pt",
            region="br",
            category="YouTube & Shorts",
            priority=8,
            published_at=base_utc - timedelta(hours=14),
            score=11.2,
            topics=["Retenção, Ganchos & Watch Time", "IA na Criação & Análise de Dados"],
            hashtags=["#WatchTime", "#YouTubeShorts", "#Retencao"],
        ),
    ]

    health = [
        SourceHealth(name="Observatório Social BR (Demo)", source_type="news", status="ok", items_found=14),
        SourceHealth(name="Creator Metrics Lab (Demo)", source_type="youtube", status="ok", items_found=11),
        SourceHealth(name="Radar TikTok & Trends (Demo)", source_type="news", status="ok", items_found=9),
        SourceHealth(name="Marketing Data Review (Demo)", source_type="podcast", status="ok", items_found=6),
        SourceHealth(name="YouTube Data API v3 (Opcional)", source_type="youtube_api", status="skipped", error_message="Modo Zero-API ativo nesta demonstração."),
        SourceHealth(name="Meta Graph API (Opcional)", source_type="meta_api", status="skipped", error_message="Modo Zero-API ativo nesta demonstração."),
    ]

    analytics = build_analytics(raw_count=40, all_unique=items)

    demo_dir = ROOT_DIR / "docs" / "demo"
    html_out = demo_dir / "demo-algoritmo-retencao.html"
    mp3_out = demo_dir / "podcast-preview.mp3"

    generate_offline_html(
        items=items,
        health=health,
        date_br=now_br,
        output_path=html_out,
        tz_name="America/Sao_Paulo",
        analytics=analytics,
        profile=profile,
    )
    print(f"[DEMO] HTML gerado: {html_out} ({html_out.stat().st_size / 1024:.1f} KB)")

    preview_script = [
        (
            VOICE_HOST_A,
            "Olá! Bem-vindos ao Radar Algoritmo e Retenção em Redes Sociais, edição demonstrativa do T N Dash Diário Bot. Eu sou o Antônio.",
        ),
        (
            VOICE_HOST_B,
            "E eu sou a Francisca! Hoje consolidamos os sinais mais quentes sobre retenção nos primeiros três segundos, alcance orgânico em Reels, YouTube Shorts e SEO social.",
        ),
        (
            VOICE_HOST_A,
            "Para abrir a bancada, um estudo aponta que vídeos curtos com retenção inicial acima de setenta e dois por cento e alto volume de envios por mensagem direta multiplicam o alcance fora da base. Confira os gráficos, hashtags e insights no painel HTML offline!",
        ),
    ]
    generate_podcast_mp3(
        items=items,
        date_br=now_br,
        output_path=mp3_out,
        profile=profile,
        analytics=analytics,
        custom_script=preview_script,
    )
    print(f"[DEMO] Podcast preview MP3 gerado: {mp3_out} ({mp3_out.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
