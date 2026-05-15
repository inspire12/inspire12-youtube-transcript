import pytest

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
            "읽기 경로를 모두 동일하게 취급하면 성능 최적화가 사용자 경험 문제로 바뀔 수 있다.",
            "CQRS나 캐시를 쓰더라도 사용자 행동 직후의 일관성 요구를 별도로 모델링해야 한다.",
        ],
        tags=["db", "architecture"],
        output_dir=tmp_path,
        interest="high",
        created_at="2026-05-15",
        definition="리드 레플리카는 읽기 부하를 분산하기 위해 원본 DB를 복제한 읽기 전용 DB다.",
        insights=["쓰기 직후 읽기에는 별도 라우팅 정책이 필요하다."],
        keywords=["replication lag: 원본 DB 변경이 복제본에 반영되기까지의 지연"],
        related_topics=["db", "architecture"],
    )

    assert note_path == tmp_path / "리드 레플리카의 함정.md"

    content = note_path.read_text(encoding="utf-8")
    assert "topic: database consistency" in content
    assert "original_md: ../output/source.md" in content
    assert '- "[db.md](tag/db.md)"' in content
    assert '- "[architecture.md](tag/architecture.md)"' in content
    assert "interest: high" in content
    assert "created_at: 2026-05-15" in content
    assert "리드 레플리카는 읽기 부하를 분산하기 위해" in content
    assert "## 요약\n\n- 쓰기 직후 읽기가" in content
    assert "- 쓰기 직후 읽기에는 별도 라우팅 정책이 필요하다." in content
    assert "- replication lag: 원본 DB 변경이 복제본에 반영되기까지의 지연" in content


def test_write_knowledge_note_requires_four_summary_items(tmp_path):
    with pytest.raises(ValueError, match="at least 4"):
        write_knowledge_note(
            title="부족한 요약",
            topic="summary quality",
            original_url="https://example.com",
            original_md="../output/source.md",
            summary=["하나", "둘", "셋"],
            tags=["software"],
            output_dir=tmp_path,
        )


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

    nested_note_dir = knowledge_dir / "topic"
    nested_note_dir.mkdir()
    (nested_note_dir / "done.md").write_text(
        "---\noriginal_md: ../output/20260513_done.md\n---\n",
        encoding="utf-8",
    )

    assert list_unsummarized_outputs(output_dir, knowledge_dir) == [pending]
