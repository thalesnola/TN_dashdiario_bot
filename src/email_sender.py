import html
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from typing import List, Optional

from .models import DigestAnalytics, FeedItem


class EmailDigestSender:
    """
    Envia o resumo executivo por e-mail via SMTP (Gmail, Outlook, corporativo)
    com o Dashboard HTML offline em anexo e, opcionalmente, o podcast MP3.
    """

    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        smtp_user: str,
        smtp_password: str,
        email_from: str,
        email_to: List[str],
        profile: dict | None = None,
    ):
        self.smtp_host = smtp_host.strip()
        self.smtp_port = int(smtp_port)
        self.smtp_user = smtp_user.strip()
        self.smtp_password = smtp_password.strip()
        self.email_from = email_from.strip() or self.smtp_user
        self.email_to = [addr.strip() for addr in email_to if addr.strip()]
        self.profile = profile or {}

    def _build_html_body(
        self,
        items: List[FeedItem],
        date_br: datetime,
        analytics: Optional[DigestAnalytics] = None,
    ) -> str:
        date_str = date_br.strftime("%d/%m/%Y")
        radar_name = html.escape(self.profile.get("name", "Radar Diário"))
        top = items[:6]

        stats_html = ""
        if analytics and analytics.top_topics:
            leader = analytics.top_topics[0]
            tags = " · ".join(html.escape(h.tag) for h in analytics.top_hashtags[:5])
            stats_html = f"""
            <div style="background:#f1f5f9;border-radius:10px;padding:14px;margin:16px 0;font-size:14px;color:#1e293b;">
              <strong>📊 Visão Geral:</strong> {analytics.total_unique} publicações únicas analisadas<br/>
              <strong>🔥 Tema líder:</strong> {html.escape(leader.name)} ({leader.share_pct:.0f}%)<br/>
              {f'<strong>🏷️ Hashtags em alta:</strong> {tags}' if tags else ''}
            </div>
            """

        rows = []
        for idx, it in enumerate(top, start=1):
            t_esc = html.escape(it.title_pt or it.title)
            s_esc = html.escape(it.summary_pt or it.summary)
            src_esc = html.escape(it.source_name)
            link_esc = html.escape(it.link, quote=True)
            rows.append(
                f"""
                <li style="margin-bottom:12px;">
                  <a href="{link_esc}" style="color:#2563eb;font-weight:700;text-decoration:none;">{idx}. {t_esc}</a>
                  <span style="color:#64748b;font-size:12px;"> ({src_esc})</span><br/>
                  <span style="color:#334155;font-size:13px;">{s_esc}</span>
                </li>
                """
            )

        return f"""<!DOCTYPE html>
<html lang="pt-BR">
<body style="font-family:Arial,sans-serif;background:#f8fafc;padding:20px;color:#0f172a;">
  <div style="max-width:680px;margin:0 auto;background:#ffffff;border-radius:14px;padding:24px;border:1px solid #e2e8f0;">
    <h2 style="margin:0 0 6px;color:#1d4ed8;">📈 {radar_name} — {date_str}</h2>
    <p style="margin:0;color:#475569;font-size:14px;">
      Segue o resumo executivo da edição. O <strong>Dashboard HTML 100% offline</strong> (com gráficos, filtros e busca) está anexado neste e-mail.
    </p>
    {stats_html}
    <h3 style="margin:18px 0 10px;color:#0f172a;">🔥 Principais Destaques</h3>
    <ol style="padding-left:18px;margin:0;">{''.join(rows)}</ol>
    <hr style="border:none;border-top:1px solid #e2e8f0;margin:20px 0;" />
    <p style="font-size:12px;color:#64748b;text-align:center;margin:0;">
      Enviado automaticamente pelo <strong>TN_dashdiario_bot</strong> •
      <a href="https://kikico.com.br/" style="color:#2563eb;">Mini-mundo de KIKICO</a> — Feito por família, para famílias!
    </p>
  </div>
</body>
</html>
"""

    def send_digest_email(
        self,
        items: List[FeedItem],
        date_br: datetime,
        html_path: Path,
        mp3_path: Optional[Path] = None,
        attach_audio: bool = False,
        analytics: Optional[DigestAnalytics] = None,
    ) -> None:
        if not self.email_to:
            raise ValueError("EMAIL_TO não configurado.")

        date_str = date_br.strftime("%d/%m/%Y")
        radar_name = self.profile.get("name", "Radar Diário")

        msg = EmailMessage()
        msg["Subject"] = f"📈 {radar_name} — Edição {date_str}"
        msg["From"] = self.email_from
        msg["To"] = ", ".join(self.email_to)

        plain_lines = [
            f"{radar_name} — {date_str}",
            f"{len(items)} novidades selecionadas. Abra o HTML anexo para o painel offline completo.",
            "",
        ]
        for idx, it in enumerate(items[:6], start=1):
            plain_lines.append(f"{idx}. {it.title_pt or it.title} ({it.source_name}) -> {it.link}")
        msg.set_content("\n".join(plain_lines))

        msg.add_alternative(self._build_html_body(items, date_br, analytics=analytics), subtype="html")

        if html_path.exists():
            msg.add_attachment(
                html_path.read_bytes(),
                maintype="text",
                subtype="html",
                filename=html_path.name,
            )

        if attach_audio and mp3_path and mp3_path.exists():
            msg.add_attachment(
                mp3_path.read_bytes(),
                maintype="audio",
                subtype="mpeg",
                filename=mp3_path.name,
            )

        if self.smtp_port == 465:
            with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, timeout=30) as server:
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
