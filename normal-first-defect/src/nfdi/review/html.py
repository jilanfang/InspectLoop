from __future__ import annotations

import html
from pathlib import Path
from typing import Iterable


def render_review_html(rows: Iterable[dict[str, object]], output_path: str | Path, title: str = "Review Queue") -> None:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    body_rows = []
    for row in rows:
        body_rows.append(
            "<tr>"
            f"<td>{html.escape(str(row.get('rank', '')))}</td>"
            f"<td>{html.escape(str(row.get('roi_id', '')))}</td>"
            f"<td>{html.escape(str(row.get('image_id', '')))}</td>"
            f"<td>{html.escape(str(row.get('bbox_xyxy', '')))}</td>"
            f"<td>{html.escape(str(row.get('risk_score', '')))}</td>"
            f"<td>{html.escape(str(row.get('review_status', 'pending')))}</td>"
            "</tr>"
        )
    document = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{html.escape(title)}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 24px; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #ddd; padding: 6px 8px; text-align: left; }}
    th {{ background: #f2f2f2; }}
  </style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <table>
    <thead><tr><th>Rank</th><th>ROI</th><th>Image</th><th>Box</th><th>Risk</th><th>Status</th></tr></thead>
    <tbody>
      {''.join(body_rows)}
    </tbody>
  </table>
</body>
</html>
"""
    output.write_text(document, encoding="utf-8")

