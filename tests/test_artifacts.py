from transcript_extractor.artifacts import write_transcript_artifacts


def test_write_transcript_artifacts_saves_original_and_links_it(tmp_path):
    metadata = {
        "title": "A/B: Test Video",
        "channel": "Test Channel",
        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    }
    transcript = [
        {"start": 0.0, "duration": 1.5, "text": "첫 번째 문장"},
        {"start": 12.0, "duration": 2.0, "text": "두 번째 문장"},
    ]

    result = write_transcript_artifacts(
        metadata=metadata,
        transcript=transcript,
        output_dir=tmp_path,
        timestamp="20260513_120000",
    )

    assert result.markdown_path.exists()
    assert result.original_path.exists()
    assert result.original_path.parent.name == "originals"

    markdown = result.markdown_path.read_text(encoding="utf-8")
    assert "**원본:** [originals/20260513_120000_AB Test Video.json]" in markdown
    assert "(originals/20260513_120000_AB Test Video.json)" in markdown
    assert "[00:00:12](https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=12s)" in markdown

    original = result.original_path.read_text(encoding="utf-8")
    assert '"text": "첫 번째 문장"' in original
