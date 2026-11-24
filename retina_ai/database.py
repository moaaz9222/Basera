"""Very small CSV-backed patient records store."""

import csv
from datetime import datetime
from pathlib import Path

from . import config

HEADER = ["Date", "Time", "Patient ID", "Name", "Risk Level", "Primary Diagnosis", "Status"]


class PatientDatabase:
    def __init__(self, path: Path = config.DATABASE_FILE):
        self.path = Path(path)

    def _ensure(self) -> None:
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("w", newline="", encoding="utf-8-sig") as f:
                csv.writer(f).writerow(HEADER)

    def add_record(self, patient_id: str, name: str, risk: float, diagnosis: str) -> bool:
        """Append one analysis result. Returns False if the file could not be written."""
        try:
            self._ensure()
            now = datetime.now()
            status = "CRITICAL" if risk > config.RISK_THRESHOLD else "STABLE"
            with self.path.open("a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([
                    now.strftime("%Y-%m-%d"),
                    now.strftime("%H:%M:%S"),
                    patient_id or "N/A",
                    name or "Unknown Patient",
                    f"{risk:.1%}",
                    diagnosis,
                    status,
                ])
            return True
        except PermissionError:
            print(f"[db] Cannot write {self.path} - is it open in Excel? Close it and retry.")
        except OSError as exc:
            print(f"[db] Save error: {exc}")
        return False

    def all_records(self) -> list[list[str]]:
        """Return all records, newest first."""
        self._ensure()
        try:
            with self.path.open("r", newline="", encoding="utf-8-sig") as f:
                reader = csv.reader(f)
                next(reader, None)
                return list(reader)[::-1]
        except OSError as exc:
            print(f"[db] Read error: {exc}")
            return []
