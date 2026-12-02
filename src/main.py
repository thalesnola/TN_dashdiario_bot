import os
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
from dotenv import load_dotenv

from .collector import collect_all_sources
from .email_sender import EmailDigestSender
from .html_gen import generate_offline_html
from .podcast_gen import generate_podcast_mp3
from .processor import process_items
from .storage import SeenStorage, StructuredArchive
from .telegram_sender import TelegramChannelSender

ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "output"
ARCHIVE_DIR = ROOT_DIR / "data" / "archive"


def _env_bool(name: str, default: bool = False) -> bool:
    val = os.getenv(name, str(default)).strip().lower()
    return val in ("1", "true", "yes", "sim")


def run() -> int:
    load_dotenv(ROOT_DIR / ".env")

    config_rel = os.getenv("RADAR_CONFIG", "config/radar.yaml").strip() or "config/radar.yaml"
    config_path = Path(config_rel)
    if not config_path.is_absolute():
        config_path = ROOT_DIR / config_path

    with config_path.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    profile = config.get("profile", {})
    radar_id = profile.get("id", "tn_dashdiario")
    radar_name = profile.get("name", "Radar Diário")
    file_prefix = profile.get("file_prefix", "radar-diario")
    seen_rel = profile.get("seen_file", "data/seen_radar.json")
    seen_path = ROOT_DIR / seen_rel
    topic_taxonomy = config.get("topic_taxonomy")

    settings = config.get("settings", {})
    tz_name = settings.get("timezone", "America/Sao_Paulo")
    max_total_items = int(settings.get("max_total_items", 20))
    max_podcast_highlights = int(settings.get("max_podcast_highlights", 6))
    min_items_to_send = int(settings.get("min_items_to_send", 1))
    archive_enabled = bool(settings.get("archive_enabled", True))

    now_br = datetime.now(ZoneInfo(tz_name))
    date_tag = now_br.strftime("%Y-%m-%d")

    dry_run = _env_bool("DRY_RUN", False)
    ignore_seen = dry_run and _env_bool("IGNORE_SEEN", False)
    skip_audio = dry_run and _env_bool("SKIP_AUDIO", False)

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    email_enabled = _env_bool("EMAIL_ENABLED", False)
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587") or 587)
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()
    email_from = os.getenv("EMAIL_FROM", smtp_user).strip()
    email_to = [e.strip() for e in os.getenv("EMAIL_TO", "").split(",") if e.strip()]
    email_attach_audio = _env_bool("EMAIL_ATTACH_AUDIO", False)

    print(
        f"[{radar_name}] Iniciando execução ({now_br.strftime('%d/%m/%Y %H:%M %Z')}) "
        f"| config={config_rel} | DRY_RUN={dry_run}"
    )

    storage = SeenStorage(seen_path)

    print("[1/6] Coletando fontes abertas (e APIs avançadas se ativadas)...")
    raw_items, health = collect_all_sources(config)
    ok_count = sum(1 for h in health if h.status == "ok")
    err_count = sum(1 for h in health if h.status == "error")
    print(f"      -> {len(raw_items)} itens brutos coletados ({ok_count} fontes com novidades, {err_count} com erro).")

    print("[2/6] Deduplicando, traduzindo, extraindo hashtags e gerando insights...")
    digest = process_items(
        raw_items,
        storage,
        max_total_items=max_total_items,
        ignore_seen=ignore_seen,
        topic_taxonomy=topic_taxonomy,
    )
    items = digest.items
    analytics = digest.analytics
    print(
        f"      -> {len(items)} destaques selecionados | "
        f"{analytics.total_unique} únicos consolidados | {len(analytics.top_hashtags)} hashtags mapeadas."
    )

    if len(items) < min_items_to_send:
        print(f"[{radar_name}] Nenhuma novidade inédita suficiente nesta janela. Encerrando.")
        return 0

    mp3_path = OUTPUT_DIR / f"{file_prefix}-{date_tag}.mp3"
    html_path = OUTPUT_DIR / f"{file_prefix}-{date_tag}.html"

    if skip_audio:
        print("[3/6] SKIP_AUDIO ativo: geração de podcast ignorada neste teste.")
    else:
        print("[3/6] Gerando podcast de bancada em MP3 (2 vozes neurais PT-BR)...")
        generate_podcast_mp3(
            items,
            now_br,
            mp3_path,
            max_highlights=max_podcast_highlights,
            profile=profile,
            analytics=analytics,
        )
        print(f"      -> Podcast salvo em: {mp3_path} ({mp3_path.stat().st_size / 1024:.1f} KB)")

    print("[4/6] Gerando Dashboard HTML 100% offline...")
    generate_offline_html(
        items=items,
        health=health,
        date_br=now_br,
        output_path=html_path,
        tz_name=tz_name,
        analytics=analytics,
        profile=profile,
    )
    print(f"      -> HTML salvo em: {html_path} ({html_path.stat().st_size / 1024:.1f} KB)")

    if archive_enabled:
        print("[5/6] Salvando base estruturada (JSONL + CSV) para consolidação mensal/anual...")
        arch = StructuredArchive(ARCHIVE_DIR)
        arch_path = arch.append_items(items, now_br, radar_id=radar_id)
        print(f"      -> Arquivo estruturado atualizado: {arch_path}")
    else:
        print("[5/6] Arquivamento estruturado desativado no config.")

    if dry_run:
        print("[6/6] DRY_RUN ativo: envio ao Telegram/E-mail e marcação de lidos ignorados.")
        return 0

    delivered_any = False

    if bot_token and chat_id:
        print("[6/6] Enviando resumo, podcast e HTML offline para o canal do Telegram...")
        tg = TelegramChannelSender(bot_token=bot_token, chat_id=chat_id, profile=profile)
        tg.send_summary(items, now_br, analytics=analytics)
        if mp3_path.exists():
            tg.send_podcast_audio(mp3_path, now_br)
        tg.send_offline_html(html_path, now_br, total_items=len(items))
        delivered_any = True

    if email_enabled:
        if not (smtp_host and smtp_user and smtp_password and email_to):
            print("[AVISO] EMAIL_ENABLED=true, mas faltam variáveis SMTP_* ou EMAIL_TO.", file=sys.stderr)
        else:
            print(f"[6/6] Enviando resumo e HTML anexo por e-mail para {len(email_to)} destinatário(s)...")
            mailer = EmailDigestSender(
                smtp_host=smtp_host,
                smtp_port=smtp_port,
                smtp_user=smtp_user,
                smtp_password=smtp_password,
                email_from=email_from,
                email_to=email_to,
                profile=profile,
            )
            mailer.send_digest_email(
                items=items,
                date_br=now_br,
                html_path=html_path,
                mp3_path=mp3_path if mp3_path.exists() else None,
                attach_audio=email_attach_audio,
                analytics=analytics,
            )
            delivered_any = True

    if not delivered_any:
        print(
            "[ERRO] Nenhum canal de entrega configurado. Configure Telegram (TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID) "
            "e/ou E-mail (EMAIL_ENABLED=true + SMTP_*) no .env/Secrets, ou rode com DRY_RUN=true.",
            file=sys.stderr,
        )
        return 1

    for it in items:
        storage.mark_seen(it.item_id)
    for raw in raw_items:
        if any(raw.link == r["link"] for it in items for r in it.related_sources):
            storage.mark_seen(raw.item_id)
    storage.prune_and_save()

    print(f"[{radar_name}] Execução concluída com sucesso!")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
