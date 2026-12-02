import html
from datetime import datetime
from pathlib import Path
from typing import List

import requests

from .models import DigestAnalytics, FeedItem

PERIOD_LABELS = {
    "diario": "Edição Diária",
    "semanal": "Edição Semanal",
    "quinzenal": "Edição Quinzenal",
    "mensal": "Edição Mensal",
}


class TelegramChannelSender:
    def __init__(self, bot_token: str, chat_id: str, profile: dict | None = None):
        self.bot_token = bot_token.strip()
        self.chat_id = chat_id.strip()
        self.profile = profile or {}
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"

    def _post(self, method: str, data: dict, files: dict | None = None) -> dict:
        url = f"{self.base_url}/{method}"
        resp = requests.post(url, data=data, files=files, timeout=90)
        if not resp.ok:
            raise RuntimeError(f"Telegram API {method} falhou ({resp.status_code}): {resp.text[:300]}")
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(f"Telegram API {method} retornou erro: {payload}")
        return payload

    def send_summary(
        self,
        items: List[FeedItem],
        date_br: datetime,
        analytics: DigestAnalytics | None = None,
    ) -> None:
        date_str = date_br.strftime("%d/%m/%Y")
        top = items[:5]
        icon = self.profile.get("icon", "📈")
        period_key = str(self.profile.get("period_label", "diario")).strip().lower()
        edicao_txt = PERIOD_LABELS.get(period_key, "Edição Diária")
        radar_name = html.escape(self.profile.get("name", "Radar Diário"))
        scope_label = html.escape(self.profile.get("scope_label", "Brasil & Mundo"))

        stats_line = ""
        if analytics and analytics.top_topics:
            leader = analytics.top_topics[0]
            stats_line = (
                f"📊 <b>Estatísticas:</b> {analytics.total_unique} itens únicos | "
                f"Tema nº 1: <b>{html.escape(leader.name)}</b> ({leader.share_pct:.0f}%)"
            )

        hashtags_line = ""
        if analytics and analytics.top_hashtags:
            tags = " ".join(html.escape(h.tag) for h in analytics.top_hashtags[:4])
            hashtags_line = f"🏷️ <b>Em alta:</b> {tags}"

        lines = [
            f"{icon} <b>{radar_name} — {edicao_txt} ({date_str})</b>",
            f"<i>{len(items)} novidades selecionadas ({scope_label})</i>",
        ]
        if stats_line:
            lines.append(stats_line)
        if hashtags_line:
            lines.append(hashtags_line)
        lines.extend(["", "🔥 <b>Principais destaques:</b>"])

        for idx, it in enumerate(top, start=1):
            title = html.escape(it.title_pt or it.title)
            source = html.escape(it.source_name)
            cat = html.escape(it.category)
            link = html.escape(it.link, quote=True)
            lines.append(f'{idx}. <b>[{cat}]</b> <a href="{link}">{title}</a> <i>({source})</i>')

        lines.extend(
            [
                "",
                "🎧 <b>Podcast de bancada (2 vozes)</b> e 📄 <b>Dashboard HTML 100% offline</b> logo abaixo.",
            ]
        )

        self._post(
            "sendMessage",
            data={
                "chat_id": self.chat_id,
                "text": "\n".join(lines),
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
        )

    def send_podcast_audio(self, mp3_path: Path, date_br: datetime) -> None:
        date_str = date_br.strftime("%d/%m/%Y")
        radar_name = self.profile.get("name", "Radar Diário")
        performer = self.profile.get("podcast_performer", "Antônio & Francisca")
        with mp3_path.open("rb") as f:
            self._post(
                "sendAudio",
                data={
                    "chat_id": self.chat_id,
                    "title": f"{radar_name} - {date_str}",
                    "performer": performer,
                    "caption": f"🎙️ Resumo em áudio — {date_str} (2 vozes neurais)",
                },
                files={"audio": (mp3_path.name, f, "audio/mpeg")},
            )

    def send_offline_html(self, html_path: Path, date_br: datetime, total_items: int) -> None:
        date_str = date_br.strftime("%d/%m/%Y")
        with html_path.open("rb") as f:
            self._post(
                "sendDocument",
                data={
                    "chat_id": self.chat_id,
                    "caption": (
                        f"📄 Edição Offline ({date_str}) — {total_items} novidades com gráficos, hashtags e insights. "
                        f"Baixe e abra no navegador mesmo sem internet."
                    ),
                },
                files={"document": (html_path.name, f, "text/html")},
            )
