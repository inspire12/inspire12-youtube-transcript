from pathlib import Path

from transcript_extractor.artifacts import sanitize_filename


def _normalize_original_md(value: str, knowledge_dir: Path) -> Path:
    raw_path = Path(value.strip())
    if raw_path.is_absolute():
        return raw_path.resolve()
    return (knowledge_dir / raw_path).resolve()


def list_unsummarized_outputs(
    output_dir: str | Path = "output",
    knowledge_dir: str | Path = "knowledge",
) -> list[Path]:
    output_path = Path(output_dir)
    knowledge_path = Path(knowledge_dir)
    summarized_paths: set[Path] = set()

    for note_path in knowledge_path.glob("*.md"):
        for line in note_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("original_md:"):
                original_md = line.split(":", 1)[1]
                summarized_paths.add(_normalize_original_md(original_md, knowledge_path))
                break

    candidates = [
        path
        for path in output_path.glob("*.md")
        if path.resolve() not in summarized_paths
    ]
    return sorted(candidates)


def write_knowledge_note(
    title: str,
    topic: str,
    original_url: str,
    original_md: str,
    summary: list[str],
    tags: list[str],
    output_dir: str | Path = "knowledge",
) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    note_path = output_path / f"{sanitize_filename(title)}.md"

    related_topics = "\n".join(f'  - "[{tag}.md](tag/{tag}.md)"' for tag in tags)
    summary_lines = "\n".join(f"- {item}" for item in summary)

    content = "\n".join(
        [
            "---",
            f"title: {title}",
            f"topic: {topic}",
            f"original_url: {original_url}",
            f"original_md: {original_md}",
            "related_topic:",
            related_topics,
            "---",
            "",
            "## 정의",
            "",
            "## 요약",
            "",
            summary_lines,
            "",
            "## 인사이트",
            "",
            "## 키워드 설명",
            "",
            "## 관련 토픽",
            "",
        ]
    )

    note_path.write_text(content, encoding="utf-8")
    return note_path
