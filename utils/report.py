from datetime import datetime
from pathlib import Path
import re

def safe_filename(topic: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", topic).strip("-").lower()
    return (slug[:60] or "research-report") + ".md"

def save_report(topic: str, report: str) -> Path:
    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)
    path = output_dir / safe_filename(topic)
    header = f"<!-- Generated {datetime.now().astimezone().isoformat()} -->\n\n"
    path.write_text(header + report, encoding="utf-8")
    return path
