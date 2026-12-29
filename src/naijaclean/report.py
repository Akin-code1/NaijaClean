import csv
import html
import io
import json
from pathlib import Path
from typing import Any


class Report(dict[str, Any]):
    def export(self, format: str = "json", path: str | Path | None = None) -> str:
        data = json.dumps(self, ensure_ascii=False, indent=2, allow_nan=False)
        if format == "html":
            data = (
                '<html lang="en"><meta charset="utf-8"><title>NaijaClean audit</title><h1>Data quality audit</h1>'
                + "".join(
                    f"<h2>{html.escape(k)}</h2><pre>{html.escape(json.dumps(v, indent=2, ensure_ascii=False))}</pre>"
                    for k, v in self.items()
                )
                + "</html>"
            )
        elif format == "csv":
            out = io.StringIO()
            writer = csv.writer(out)
            writer.writerow(["metric", "json_value"])
            for k, v in self.items():
                writer.writerow([k, json.dumps(v, ensure_ascii=False)])
            data = out.getvalue()
        elif format != "json":
            raise ValueError("expected json, html or csv")
        if path is not None:
            Path(path).write_text(data, encoding="utf8")
        return data
