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


def test_list_pending_outputs_returns_unsummarized_markdown(tmp_path):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()
    pending = output_dir / "source.md"
    pending.write_text("# Source", encoding="utf-8")

    result = mcp_server.list_pending_outputs(
        output_dir=str(output_dir),
        knowledge_dir=str(knowledge_dir),
    )

    assert result == {"pending": [str(pending)]}


def test_create_knowledge_note_uses_llm_generated_content(tmp_path):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()
    source = output_dir / "source.md"
    source.write_text("# Source\n\n**URL:** https://example.com/source", encoding="utf-8")

    result = mcp_server.create_knowledge_note(
        output_markdown=str(source),
        title="LLM이 만든 제목",
        topic="llm generated topic",
        tags=["software"],
        summary=["요약 1", "요약 2", "요약 3", "요약 4"],
        knowledge_dir=str(knowledge_dir),
        interest="high",
        created_at="2026-05-15",
        definition="LLM이 만든 정의",
        insights=["인사이트 1"],
        keywords=["키워드: 설명"],
        related_topics=["software"],
    )

    note_path = knowledge_dir / "LLM이 만든 제목.md"
    assert result == {"knowledge_path": str(note_path)}
    content = note_path.read_text(encoding="utf-8")
    assert "topic: llm generated topic" in content
    assert "original_url: https://example.com/source" in content
    assert f"original_md: ../{source.as_posix()}" in content
    assert "interest: high" in content
    assert "created_at: 2026-05-15" in content
    assert "LLM이 만든 정의" in content
    assert "- 요약 1" in content
    assert "- 인사이트 1" in content


def test_list_available_tags_returns_nested_tag_names(tmp_path):
    tag_dir = tmp_path / "knowledge-sw" / "tag"
    tag_dir.mkdir(parents=True)
    (tag_dir / "db.md").write_text("# db", encoding="utf-8")
    sector_dir = tag_dir / "sector"
    sector_dir.mkdir()
    (sector_dir / "software.md").write_text("# software", encoding="utf-8")

    result = mcp_server.list_available_tags(str(tmp_path / "knowledge-sw"))

    assert result == {"tags": ["db", "sector/software"]}
