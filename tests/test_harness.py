import json

from transcript_extractor.harness import main


def test_harness_prepare_generates_plan(tmp_path, capsys):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()
    source = output_dir / "20260513_pending.md"
    source.write_text("# Pending\n\n**URL:** https://example.com", encoding="utf-8")

    plan = tmp_path / "plans" / "pending-summary.json"
    exit_code = main(
        [
            "prepare",
            "--plan",
            str(plan),
            "--output-dir",
            str(output_dir),
            "--knowledge-dir",
            str(knowledge_dir),
        ]
    )

    assert exit_code == 0
    assert json.loads(plan.read_text(encoding="utf-8"))[0]["output_markdown"] == str(source)
    output = capsys.readouterr().out
    assert "review_plan=" in output


def test_harness_apply_creates_knowledge_notes(tmp_path, capsys):
    output_dir = tmp_path / "output"
    knowledge_dir = tmp_path / "knowledge"
    output_dir.mkdir()
    knowledge_dir.mkdir()
    source = output_dir / "20260513_pending.md"
    source.write_text("# Pending\n\n**URL:** https://example.com", encoding="utf-8")
    plan = tmp_path / "pending-summary.json"
    plan.write_text(
        json.dumps(
            [
                {
                    "output_markdown": str(source),
                    "title": "Pending Summary",
                    "topic": "pending topic",
                    "tags": ["software"],
                    "summary": ["핵심 요약 1", "핵심 요약 2", "핵심 요약 3", "핵심 요약 4"],
                }
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    exit_code = main(["apply", "--plan", str(plan), "--knowledge-dir", str(knowledge_dir)])

    assert exit_code == 0
    assert (knowledge_dir / "Pending Summary.md").exists()
    output = capsys.readouterr().out
    assert "created=1" in output
