import csv
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

from .models import FeedItem


class SeenStorage:
    """Mantém histórico leve de itens já enviados para evitar repetições entre edições."""

    def __init__(self, path: Path, retention_days: int = 30):
        self.path = path
        self.retention_days = retention_days
        self._data: Dict[str, str] = {}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                self._data = {str(k): str(v) for k, v in raw.items()}
        except Exception:
            self._data = {}

    @staticmethod
    def make_id(link: str, title: str) -> str:
        norm = f"{link.strip().lower()}|{title.strip().lower()}"
        return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]

    def is_seen(self, item_id: str) -> bool:
        return item_id in self._data

    def mark_seen(self, item_id: str) -> None:
        self._data[item_id] = datetime.now(timezone.utc).isoformat()

    def prune_and_save(self) -> None:
        cutoff = datetime.now(timezone.utc) - timedelta(days=self.retention_days)
        pruned: Dict[str, str] = {}
        for k, v in self._data.items():
            try:
                dt = datetime.fromisoformat(v)
                if dt >= cutoff:
                    pruned[k] = v
            except Exception:
                continue
        self._data = pruned
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


class StructuredArchive:
    """
    Armazena itens estruturados por mês em JSONL e CSV (data/archive/YYYY-MM.*).
    Permite consolidação mensal e anual para análise de tendências, leads e campanhas.
    """

    CSV_FIELDS = [
        "run_date",
        "radar_id",
        "item_id",
        "published_at",
        "title_pt",
        "source_name",
        "source_type",
        "region",
        "category",
        "topics",
        "hashtags",
        "score",
        "related_count",
        "link",
        "summary_pt",
    ]

    def __init__(self, archive_dir: Path):
        self.archive_dir = archive_dir
        self.archive_dir.mkdir(parents=True, exist_ok=True)

    def append_items(self, items: List[FeedItem], run_dt: datetime, radar_id: str) -> Path:
        month_key = run_dt.strftime("%Y-%m")
        jsonl_path = self.archive_dir / f"{month_key}.jsonl"
        csv_path = self.archive_dir / f"{month_key}.csv"

        existing_ids = set()
        if jsonl_path.exists():
            for line in jsonl_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                try:
                    rec = json.loads(line)
                    if rec.get("item_id"):
                        existing_ids.add(rec["item_id"])
                except Exception:
                    continue

        new_records: List[dict] = []
        for it in items:
            if it.item_id in existing_ids:
                continue
            existing_ids.add(it.item_id)
            new_records.append(
                {
                    "run_date": run_dt.strftime("%Y-%m-%d"),
                    "radar_id": radar_id,
                    "item_id": it.item_id,
                    "published_at": it.published_at.isoformat(),
                    "title_pt": it.title_pt or it.title,
                    "source_name": it.source_name,
                    "source_type": it.source_type,
                    "region": it.region,
                    "category": it.category,
                    "topics": it.topics,
                    "hashtags": it.hashtags,
                    "score": round(it.score, 2),
                    "related_count": len(it.related_sources),
                    "link": it.link,
                    "summary_pt": it.summary_pt or it.summary,
                    "metrics": it.metrics,
                }
            )

        if not new_records:
            return jsonl_path

        with jsonl_path.open("a", encoding="utf-8") as jf:
            for rec in new_records:
                jf.write(json.dumps(rec, ensure_ascii=False) + "\n")

        write_header = not csv_path.exists() or csv_path.stat().st_size == 0
        with csv_path.open("a", encoding="utf-8-sig", newline="") as cf:
            writer = csv.DictWriter(cf, fieldnames=self.CSV_FIELDS)
            if write_header:
                writer.writeheader()
            for rec in new_records:
                writer.writerow(
                    {
                        "run_date": rec["run_date"],
                        "radar_id": rec["radar_id"],
                        "item_id": rec["item_id"],
                        "published_at": rec["published_at"],
                        "title_pt": rec["title_pt"],
                        "source_name": rec["source_name"],
                        "source_type": rec["source_type"],
                        "region": rec["region"],
                        "category": rec["category"],
                        "topics": " | ".join(rec["topics"]),
                        "hashtags": " ".join(rec["hashtags"]),
                        "score": rec["score"],
                        "related_count": rec["related_count"],
                        "link": rec["link"],
                        "summary_pt": rec["summary_pt"],
                    }
                )

        return jsonl_path
