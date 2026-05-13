from dataclasses import dataclass

from transcript_extractor import mcp_server


@dataclass
class Snippet:
    start: float
    duration: float
    text: str


class FakeTranscriptApi:
    def fetch(self, video_id, languages):
        assert video_id == "dQw4w9WgXcQ"
        assert languages == ["ko"]
        return [Snippet(start=3.0, duration=2.5, text="테스트 자막")]


def test_fetch_youtube_transcript_saves_artifacts(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp_server, "YouTubeTranscriptApi", lambda: FakeTranscriptApi())
    monkeypatch.setattr(
        mcp_server,
        "get_video_metadata",
        lambda video_id: {
            "title": "MCP Test",
            "channel": "Test Channel",
            "url": f"https://www.youtube.com/watch?v={video_id}",
        },
    )

    result = mcp_server.fetch_youtube_transcript(
        "https://youtu.be/dQw4w9WgXcQ",
        output_dir=str(tmp_path),
    )

    assert result["video_id"] == "dQw4w9WgXcQ"
    assert result["markdown_path"].endswith(".md")
    assert result["original_path"].endswith(".json")
    assert "originals" in result["original_path"]
