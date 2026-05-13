from transcript_extractor.cli import main
import json
import subprocess


def test_pending_command_prints_unsummarized_outputs(tmp_path, capsys):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()
    pending = output_dir / "20260513_pending.md"
    pending.write_text("# pending", encoding="utf-8")

    exit_code = main(
        [
            "pending",
            "--output-dir",
            str(output_dir),
            "--knowledge-dir",
            str(knowledge_dir),
        ]
    )

    assert exit_code == 0
    assert str(pending) in capsys.readouterr().out


def test_summarize_output_command_creates_knowledge_note(tmp_path, capsys):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()
    source = output_dir / "20260513_json.md"
    source.write_text(
        "\n".join(
            [
                "# JSON 주석",
                "",
                "**URL:** https://example.com/json",
                "",
                "## 트랜스크립트",
                "",
                "JSON에는 주석이 없다.",
            ]
        ),
        encoding="utf-8",
    )

    exit_code = main(
        [
            "summarize-output",
            str(source),
            "--title",
            "JSON이 주석을 지원하지 않는 이유",
            "--topic",
            "JSON comments",
            "--tag",
            "programming-language",
            "--summary",
            "JSON은 기계가 일관되게 읽는 데이터 교환 포맷이다.",
            "--summary",
            "주석을 허용하면 구현별 해석 차이가 생길 수 있다.",
            "--summary",
            "설정 파일에는 JSONC나 YAML 같은 대체 포맷을 고려할 수 있다.",
            "--summary",
            "데이터 포맷은 편의성보다 상호운용성을 우선할 때가 있다.",
            "--knowledge-dir",
            str(knowledge_dir),
        ]
    )

    assert exit_code == 0
    note = knowledge_dir / "JSON이 주석을 지원하지 않는 이유.md"
    assert note.exists()
    content = note.read_text(encoding="utf-8")
    assert "original_url: https://example.com/json" in content
    assert f"original_md: ../{source.as_posix()}" in content
    assert '- "[programming-language.md](tag/programming-language.md)"' in content
    assert str(note) in capsys.readouterr().out


def test_summarize_pending_command_creates_notes_from_plan(tmp_path, capsys):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()

    first = output_dir / "20260513_first.md"
    second = output_dir / "20260513_second.md"
    first.write_text("# 첫 번째\n\n**URL:** https://example.com/first", encoding="utf-8")
    second.write_text("# 두 번째\n\n**URL:** https://example.com/second", encoding="utf-8")

    plan = tmp_path / "plan.json"
    plan.write_text(
        json.dumps(
            [
                {
                    "output_markdown": str(first),
                    "title": "첫 번째 요약",
                    "topic": "first topic",
                    "tags": ["db"],
                    "summary": ["첫 번째 핵심 요약", "두 번째 핵심 요약", "세 번째 핵심 요약", "네 번째 핵심 요약"],
                },
                {
                    "output_markdown": str(second),
                    "title": "두 번째 요약",
                    "topic": "second topic",
                    "tags": ["architecture", "software"],
                    "summary": ["첫 번째 핵심 요약", "두 번째 핵심 요약", "세 번째 핵심 요약", "네 번째 핵심 요약"],
                },
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    exit_code = main(
        [
            "summarize-pending",
            "--plan",
            str(plan),
            "--knowledge-dir",
            str(knowledge_dir),
        ]
    )

    assert exit_code == 0
    assert (knowledge_dir / "첫 번째 요약.md").exists()
    assert (knowledge_dir / "두 번째 요약.md").exists()
    output = capsys.readouterr().out
    assert "created=2" in output


def test_generate_plan_command_writes_pending_plan(tmp_path, capsys):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    tag_dir = knowledge_dir / "tag" / "tech"
    output_dir.mkdir()
    tag_dir.mkdir(parents=True)
    (tag_dir / "db.md").write_text("", encoding="utf-8")
    (tag_dir / "architecture.md").write_text("", encoding="utf-8")

    source = output_dir / "20260513_db.md"
    source.write_text(
        "\n".join(
            [
                "# 리드 레플리카",
                "",
                "**URL:** https://example.com/db",
                "",
                "## 트랜스크립트",
                "",
                "DB 복제 지연 때문에 읽기 일관성 문제가 발생한다.",
            ]
        ),
        encoding="utf-8",
    )

    plan = tmp_path / "pending-summary.json"
    exit_code = main(
        [
            "generate-plan",
            "--plan",
            str(plan),
            "--output-dir",
            str(output_dir),
            "--knowledge-dir",
            str(knowledge_dir),
        ]
    )

    assert exit_code == 0
    items = json.loads(plan.read_text(encoding="utf-8"))
    assert items[0]["output_markdown"] == str(source)
    assert items[0]["title"] == "리드 레플리카"
    assert items[0]["original_url"] == "https://example.com/db"
    assert "tech/db" in items[0]["tags"]
    assert len(items[0]["summary"]) >= 4
    assert str(plan) in capsys.readouterr().out


def test_generate_plan_command_can_use_llm_cli_for_summary(tmp_path, monkeypatch):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()
    source = output_dir / "20260513_llm.md"
    source.write_text("# LLM 요약\n\n**URL:** https://example.com\n\n본문입니다.", encoding="utf-8")

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=args[0],
            returncode=0,
            stdout=json.dumps(["요약 1", "요약 2", "요약 3", "요약 4"], ensure_ascii=False),
            stderr="",
        )

    monkeypatch.setattr("transcript_extractor.cli.subprocess.run", fake_run)

    plan = tmp_path / "pending-summary.json"
    exit_code = main(
        [
            "generate-plan",
            "--plan",
            str(plan),
            "--output-dir",
            str(output_dir),
            "--knowledge-dir",
            str(knowledge_dir),
            "--llm",
        ]
    )

    assert exit_code == 0
    items = json.loads(plan.read_text(encoding="utf-8"))
    assert items[0]["summary"] == ["요약 1", "요약 2", "요약 3", "요약 4"]


def test_summarize_output_rejects_less_than_four_summary_lines(tmp_path):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()
    source = output_dir / "20260513_short.md"
    source.write_text("# Short\n\n**URL:** https://example.com", encoding="utf-8")

    exit_code = main(
        [
            "summarize-output",
            str(source),
            "--title",
            "Short",
            "--topic",
            "short",
            "--tag",
            "software",
            "--summary",
            "too short",
            "--knowledge-dir",
            str(knowledge_dir),
        ]
    )

    assert exit_code == 1
