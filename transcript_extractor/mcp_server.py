from pathlib import Path
from typing import Any

from googletrans import Translator
from mcp.server.fastmcp import FastMCP
from youtube_transcript_api import YouTubeTranscriptApi

from transcript_extractor.artifacts import write_transcript_artifacts
from transcript_extractor.extractor import extract_video_id, get_video_metadata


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


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
