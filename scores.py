"""One local personal best per pilot. No network or account required."""

import json
from pathlib import Path
import sys

DATA = Path.home() / (
    "Library/Application Support/VOID" if sys.platform == "darwin" else ".void"
)


class Scores:
    def __init__(self, path=None):
        self.path = path or DATA / "pilots.json"
        self.name = ""
        self.records = {}
        self.error = False
        try:
            data = json.loads(self.path.read_text(encoding="utf8"))
            self.name = str(data["pilot"])[:12]
            for name, pair in data["records"].items():
                score, wave = pair
                self.records[name[:12]] = (int(score), int(wave))
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError, AttributeError, TypeError):
            self.error = True

    def leaders(self):
        return sorted(self.records.items(), key=lambda row: row[1], reverse=True)[:10]

    def save(self, name, run=None):
        name = name.strip()
        if not name:
            return
        self.name = next(
            (old for old in self.records if old.casefold() == name.casefold()), name
        )
        if run is not None:
            self.records[self.name] = max(run, self.records.get(self.name, (0, 0)))
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix(".tmp")
            temp.write_text(
                json.dumps({"pilot": self.name, "records": self.records}),
                encoding="utf8",
            )
            temp.replace(self.path)
            self.error = False
        except OSError:
            self.error = True
