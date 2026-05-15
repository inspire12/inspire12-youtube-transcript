from pathlib import Path
import re
from typing import Any

from googletrans import Translator
from mcp.server.fastmcp import FastMCP
from youtube_transcript_api import YouTubeTranscriptApi

from transcript_extractor.artifacts import write_transcript_artifacts
from transcript_extractor.extractor import extract_video_id, get_video_metadata
from transcript_extractor.knowledge_notes import (
    list_unsummarized_outputs,
    write_knowledge_note,
)


mcp = FastMCP("knowledge-scrapper")


def _snippet_to_dict(snippet: Any) -> dict[str, Any]:
    return {
        "start": float(getattr(snippet, "start", 0)),
        "duration": float(getattr(snippet, "duration", 0)),
        "text": getattr(snippet, "text", ""),
    }


@mcp.tool()
def fetch_youtube_transcript(
    source: str,
    language: str = "ko",
    translate: bool = False,
    output_dir: str = "output",
) -> dict[str, str]:
    """Fetch a YouTube transcript, save the raw original, and create a Markdown note linking it."""
    video_id = extract_video_id(source)
    url = f"https://www.youtube.com/watch?v={video_id}"

    metadata = get_video_metadata(video_id) or {
        "title": video_id,
        "channel": "Unknown",
        "url": url,
    }

    api = YouTubeTranscriptApi()
    fetched = api.fetch(video_id=video_id, languages=[language])
    transcript = [_snippet_to_dict(entry) for entry in fetched]

    if translate:
        translator = Translator()
        for entry in transcript:
            entry["translated_text"] = translator.translate(entry["text"], dest="ko").text

    result = write_transcript_artifacts(
        metadata=metadata,
        transcript=transcript,
        output_dir=Path(output_dir),
    )

    return {
        "video_id": video_id,
        "markdown_path": str(result.markdown_path),
        "original_path": str(result.original_path),
    }


@mcp.tool()
def list_pending_outputs(
    output_dir: str = "output",
    knowledge_dir: str = "knowledge-sw",
) -> dict[str, list[str]]:
    """List output Markdown files that do not yet have knowledge notes."""
    pending = list_unsummarized_outputs(output_dir=output_dir, knowledge_dir=knowledge_dir)
    return {"pending": [str(path) for path in pending]}


@mcp.tool()
def list_available_tags(knowledge_dir: str = "knowledge-sw") -> dict[str, list[str]]:
    """List existing tag names under a knowledge directory."""
    tag_dir = Path(knowledge_dir) / "tag"
    tags = [
        str(path.relative_to(tag_dir).with_suffix(""))
        for path in tag_dir.rglob("*.md")
    ] if tag_dir.exists() else []
    return {"tags": sorted(tags)}


@mcp.tool()
def create_knowledge_note(
    output_markdown: str,
    title: str,
    topic: str,
    tags: list[str],
    summary: list[str],
    knowledge_dir: str = "knowledge-sw",
    original_url: str | None = None,
    interest: str = "medium",
    created_at: str | None = None,
    definition: str = "",
    insights: list[str] | None = None,
    keywords: list[str] | None = None,
    related_topics: list[str] | None = None,
) -> dict[str, str]:
    """Create a knowledge note from LLM-generated content fields."""
    markdown_path = Path(output_markdown)
    note_path = write_knowledge_note(
        title=title,
        topic=topic,
        original_url=original_url or _extract_url(markdown_path),
        original_md=f"../{markdown_path.as_posix()}",
        summary=summary,
        tags=tags,
        output_dir=knowledge_dir,
        interest=interest,
        created_at=created_at,
        definition=definition,
        insights=insights,
        keywords=keywords,
        related_topics=related_topics,
    )
    return {"knowledge_path": str(note_path)}


def _extract_url(markdown_path: Path) -> str:
    for line in markdown_path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\*\*URL:\*\*\s*(.+)", line)
        if match:
            return match.group(1).strip()
    return ""


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
