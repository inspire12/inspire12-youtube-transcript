from transcript_extractor.knowledge_notes import list_unsummarized_outputs, write_knowledge_note


def test_write_knowledge_note_links_original_and_tags(tmp_path):
    note_path = write_knowledge_note(
        title="리드 레플리카의 함정",
        topic="database consistency",
        original_url="https://www.youtube.com/shorts/3zNgQ0jMjkk",
        original_md="../output/source.md",
        summary=[
            "쓰기 직후 읽기가 리드 레플리카로 가면 복제 지연 때문에 새 글이 안 보일 수 있다.",
            "해결은 짧은 시간 동안 마스터 읽기를 강제하거나 데이터별 일관성 정책을 분리하는 것이다.",
        ],
        tags=["db", "architecture"],
        output_dir=tmp_path,
    )

    assert note_path == tmp_path / "리드 레플리카의 함정.md"

    content = note_path.read_text(encoding="utf-8")
    assert "topic: database consistency" in content
    assert "original_md: ../output/source.md" in content
    assert '- "[db.md](tag/db.md)"' in content
    assert '- "[architecture.md](tag/architecture.md)"' in content
    assert "## 요약\n\n- 쓰기 직후 읽기가" in content


def test_list_unsummarized_outputs_skips_existing_original_md_links(tmp_path):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()

    summarized = output_dir / "20260513_done.md"
    pending = output_dir / "20260513_pending.md"
    ignored_original = output_dir / "originals" / "raw.json"
    summarized.write_text("# done", encoding="utf-8")
    pending.write_text("# pending", encoding="utf-8")
    ignored_original.parent.mkdir()
    ignored_original.write_text("{}", encoding="utf-8")

    (knowledge_dir / "done.md").write_text(
        "---\noriginal_md: ../output/20260513_done.md\n---\n",
        encoding="utf-8",
    )

    assert list_unsummarized_outputs(output_dir, knowledge_dir) == [pending]
