import asyncio
import re
import tempfile
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

import edge_tts
from pydub import AudioSegment

from .models import DigestAnalytics, FeedItem

VOICE_HOST_A = "pt-BR-AntonioNeural"
VOICE_HOST_B = "pt-BR-FranciscaNeural"

MESES_PT = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril",
    5: "maio", 6: "junho", 7: "julho", 8: "agosto",
    9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro",
}

PERIOD_TEXTS = {
    "diario": ("Hoje", "edição diária de", "de hoje", "Até amanhã!"),
    "semanal": ("Nesta semana", "edição semanal de", "da semana", "Até a próxima semana!"),
    "quinzenal": ("Nesta quinzena", "edição quinzenal de", "da quinzena", "Até a próxima quinzena!"),
    "mensal": ("Neste mês", "edição mensal de", "do mês", "Até o próximo mês!"),
}


def _clean_for_speech(text: str) -> str:
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[*_`#\[\]<>|]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def build_podcast_script(
    items: List[FeedItem],
    date_br: datetime,
    max_highlights: int = 6,
    profile: dict | None = None,
    analytics: DigestAnalytics | None = None,
) -> List[Tuple[str, str]]:
    """Cria roteiro de bancada entre dois apresentadores (Antônio e Francisca)."""
    prof = profile or {}
    period_key = str(prof.get("period_label", "diario")).strip().lower()
    periodo_intro, edicao_label, fechamento_periodo, despedida = PERIOD_TEXTS.get(
        period_key, PERIOD_TEXTS["diario"]
    )
    show_name = prof.get("podcast_show_name", "Radar Diário")
    intro_scope = prof.get(
        "podcast_intro_scope",
        "nas principais fontes monitoradas no Brasil e no mundo",
    )
    mid_comment = prof.get(
        "podcast_mid_comment",
        "O segredo está em transformar esses sinais em decisões práticas de conteúdo, posicionamento e estratégia.",
    )

    dia = date_br.day
    mes = MESES_PT[date_br.month]
    ano = date_br.year

    top_items = items[:max_highlights]
    total = len(items)
    total_unique = analytics.total_unique if analytics and analytics.total_unique else total

    top_topic_note = ""
    if analytics and analytics.top_topics:
        leader = analytics.top_topics[0]
        top_topic_note = (
            f" O tema dominante foi {leader.name}, concentrando {leader.share_pct:.0f} por cento "
            f"das {total_unique} publicações únicas analisadas."
        )

    lines: List[Tuple[str, str]] = [
        (
            VOICE_HOST_A,
            f"Olá! Bem-vindos ao {show_name}, {edicao_label} {dia} de {mes} de {ano}. Eu sou o Antônio.",
        ),
        (
            VOICE_HOST_B,
            f"E eu sou a Francisca! {periodo_intro} mapeamos {total_unique} novidades confiáveis {intro_scope}.{top_topic_note} "
            f"Separamos os {len(top_items)} destaques principais para você ouvir em poucos minutos.",
        ),
    ]

    transitions_a = [
        "Para abrir nossa bancada, olha o que ganhou destaque em",
        "Seguindo em frente, outro assunto quente veio de",
        "Mudando um pouco o foco, vale muita atenção ao que saiu em",
        "E para completar nossa rodada, temos um ponto bem interessante de",
    ]
    transitions_b = [
        "Pois é, Antônio! E na mesma linha, chama atenção o que apareceu em",
        "Exatamente! Agora olha esse outro destaque vindo de",
        "Isso mesmo. E não dá para deixar passar o conteúdo publicado por",
        "Concordo totalmente. Fechando os destaques, olha o que trouxe",
    ]

    idx_a = 0
    idx_b = 0

    for i, item in enumerate(top_items):
        is_host_a = (i % 2 == 0)
        voice = VOICE_HOST_A if is_host_a else VOICE_HOST_B

        title = _clean_for_speech(item.title_pt or item.title)
        summary = _clean_for_speech(item.summary_pt or item.summary)
        source = _clean_for_speech(item.source_name)

        if is_host_a:
            intro = transitions_a[idx_a % len(transitions_a)]
            idx_a += 1
        else:
            intro = transitions_b[idx_b % len(transitions_b)]
            idx_b += 1

        extra_coverage = ""
        if item.related_sources:
            extra_names = ", ".join(r["source"] for r in item.related_sources[:2])
            extra_coverage = f" Esse tema também repercutiu em {extra_names}."

        speech = f"{intro} {source}: {title}. {summary}{extra_coverage}"
        lines.append((voice, speech))

        if i == 1 and len(top_items) > 3:
            lines.append((VOICE_HOST_A, mid_comment))
        elif i == 3 and len(top_items) > 5:
            lines.append(
                (
                    VOICE_HOST_B,
                    "Sem dúvida! Lembrando que todos os links originais, gráficos de hashtags e insights estão no arquivo HTML offline.",
                )
            )

    lines.append(
        (
            VOICE_HOST_A,
            f"E esse foi o nosso resumo {fechamento_periodo} com os principais pontos das {total} novidades selecionadas.",
        )
    )
    lines.append(
        (
            VOICE_HOST_B,
            f"Abra o arquivo HTML para ler os resumos completos, filtrar por categoria e acessar os links mesmo sem internet. {despedida}",
        )
    )
    return lines


async def _synthesize_segments(
    script: List[Tuple[str, str]], tmp_dir: Path
) -> List[Path]:
    paths: List[Path] = []
    for idx, (voice, text) in enumerate(script):
        seg_path = tmp_dir / f"seg_{idx:03d}.mp3"
        communicate = edge_tts.Communicate(text=text, voice=voice, rate="+4%")
        await communicate.save(str(seg_path))
        paths.append(seg_path)
    return paths


def generate_podcast_mp3(
    items: List[FeedItem],
    date_br: datetime,
    output_path: Path,
    max_highlights: int = 6,
    profile: dict | None = None,
    analytics: DigestAnalytics | None = None,
    custom_script: List[Tuple[str, str]] | None = None,
) -> Path:
    script = custom_script or build_podcast_script(
        items,
        date_br,
        max_highlights=max_highlights,
        profile=profile,
        analytics=analytics,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        segment_paths = asyncio.run(_synthesize_segments(script, tmp_dir))

        try:
            combined = AudioSegment.silent(duration=250)
            pause = AudioSegment.silent(duration=380)
            for seg_file in segment_paths:
                seg_audio = AudioSegment.from_mp3(str(seg_file))
                combined += seg_audio + pause
            combined.export(str(output_path), format="mp3", bitrate="64k")
        except Exception:
            with output_path.open("wb") as out_f:
                for seg_file in segment_paths:
                    out_f.write(seg_file.read_bytes())

    return output_path
