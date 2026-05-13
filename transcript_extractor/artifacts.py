import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ArtifactResult:
    markdown_path: Path
    original_path: Path


def sanitize_filename(filename: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "", filename).strip()


def format_timestamp(seconds: float) -> str:
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def write_transcript_artifacts(
    metadata: dict[str, str],
    transcript: list[dict[str, Any]],
    output_dir: str | Path = "output",
    timestamp: str | None = None,
) -> ArtifactResult:
    output_path = Path(output_dir)
    originals_path = output_path / "originals"
    originals_path.mkdir(parents=True, exist_ok=True)

    if timestamp is None:
        import datetime

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    title = metadata.get("title") or "untitled"
    base_name = f"{timestamp}_{sanitize_filename(title)}"
    markdown_path = output_path / f"{base_name}.md"
    original_path = originals_path / f"{base_name}.json"
    original_relative = original_path.relative_to(output_path)

    original_path.write_text(
        json.dumps(
            {
                "metadata": metadata,
                "transcript": transcript,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    base_url = metadata.get("url", "")
    lines = [
        f"# {title}",
        "",
        f"**분류:** {metadata.get('category', 'uncategorized')}",
        "",
        f"**채널명:** {metadata.get('channel', 'Unknown')}",
        "",
        f"**URL:** {base_url}",
        "",
        f"**원본:** [{original_relative}]({original_relative})",
        "",
        "---",
        "",
        "## 트랜스크립트",
        "",
    ]

    for entry in transcript:
        start = float(entry.get("start", 0))
        timestamp_link = f"[{format_timestamp(start)}]({base_url}&t={int(start)}s)"
        lines.append(f"{timestamp_link} {entry.get('text', '')}")

    markdown_path.write_text("\n".join(lines), encoding="utf-8")
    return ArtifactResult(markdown_path=markdown_path, original_path=original_path)
