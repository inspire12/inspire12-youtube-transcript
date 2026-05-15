from datetime import date
from pathlib import Path

from transcript_extractor.artifacts import sanitize_filename

MIN_SUMMARY_ITEMS = 4


def _normalize_original_md(value: str, knowledge_dir: Path) -> Path:
    raw_path = Path(value.strip())
    if raw_path.is_absolute():
        return raw_path.resolve()
    return (knowledge_dir / raw_path).resolve()


def list_unsummarized_outputs(
    output_dir: str | Path = "output",
    knowledge_dir: str | Path = "knowledge-sw",
) -> list[Path]:
    output_path = Path(output_dir)
    knowledge_path = Path(knowledge_dir)
    summarized_paths: set[Path] = set()

    for note_path in knowledge_path.rglob("*.md"):
        if "tag" in note_path.parts or "template" in note_path.parts:
            continue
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


def _bullet_lines(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def _tag_link(tag: str) -> str:
    return f'  - "[{tag}.md](tag/{tag}.md)"'


def write_knowledge_note(
    title: str,
    topic: str,
    original_url: str,
    original_md: str,
    summary: list[str],
    tags: list[str],
    output_dir: str | Path = "knowledge-sw",
    interest: str = "medium",
    created_at: str | None = None,
    definition: str = "",
    insights: list[str] | None = None,
    keywords: list[str] | None = None,
    related_topics: list[str] | None = None,
) -> Path:
    if len(summary) < MIN_SUMMARY_ITEMS:
        raise ValueError(f"summary must contain at least {MIN_SUMMARY_ITEMS} items")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    note_path = output_path / f"{sanitize_filename(title)}.md"

    related_topic_links = "\n".join(_tag_link(tag) for tag in tags)
    summary_lines = _bullet_lines(summary)
    insight_lines = _bullet_lines(insights or [])
    keyword_lines = _bullet_lines(keywords or [])
    related_topic_lines = _bullet_lines(related_topics or tags)

    content = "\n".join(
        [
            "---",
            f"title: {title}",
            f"topic: {topic}",
            f"original_url: {original_url}",
            f"original_md: {original_md}",
            "related_topic:",
            related_topic_links,
            f"interest: {interest}",
            f"created_at: {created_at or date.today().isoformat()}",
            "---",
            "",
            "## 정의",
            "",
            definition,
            "",
            "## 요약",
            "",
            summary_lines,
            "",
            "## 인사이트",
            "",
            insight_lines,
            "",
            "## 키워드 설명",
            "",
            keyword_lines,
            "",
            "## 관련 토픽",
            "",
            related_topic_lines,
            "",
        ]
    )

    note_path.write_text(content, encoding="utf-8")
    return note_path
