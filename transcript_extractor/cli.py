import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from transcript_extractor.knowledge_notes import (
    list_unsummarized_outputs,
    write_knowledge_note,
)


def _extract_title(markdown_path: Path) -> str:
    for line in markdown_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return markdown_path.stem


def _extract_url(markdown_path: Path) -> str:
    for line in markdown_path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\*\*URL:\*\*\s*(.+)", line)
        if match:
            return match.group(1).strip()
    return ""


MIN_SUMMARY_LINES = 4


def _extract_summary_seed(markdown_path: Path) -> list[str]:
    seeds = []
    for line in markdown_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("**") or stripped == "---":
            continue
        if stripped.startswith("[") and ") " in stripped:
            stripped = stripped.split(") ", 1)[1]
        seeds.append(stripped[:160])
        if len(seeds) == MIN_SUMMARY_LINES:
            return seeds

    while len(seeds) < MIN_SUMMARY_LINES:
        seeds.append("요약을 작성하세요.")
    return seeds


def _extract_body_for_llm(markdown_path: Path, max_chars: int = 12000) -> str:
    return markdown_path.read_text(encoding="utf-8")[:max_chars]


def _parse_llm_summary(raw_output: str) -> list[str]:
    stripped = raw_output.strip()
    try:
        parsed = json.loads(stripped)
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
    except json.JSONDecodeError:
        pass

    lines = []
    for line in stripped.splitlines():
        cleaned = re.sub(r"^\s*[-*\d.)]+\s*", "", line).strip()
        if cleaned:
            lines.append(cleaned)
    return lines


def _llm_summary(markdown_path: Path, llm_command: str = "llm", model: str | None = None) -> list[str]:
    prompt = "\n".join(
        [
            "다음 Markdown 문서를 한국어 지식 노트용으로 요약하세요.",
            "반드시 JSON 배열만 출력하세요.",
            "배열에는 4개 이상의 문자열을 넣으세요.",
            "각 문자열은 핵심 내용, 원인/맥락, 실무적 의미, 주의점을 담은 한 문장이어야 합니다.",
            "",
            _extract_body_for_llm(markdown_path),
        ]
    )
    command = [llm_command]
    if model:
        command.extend(["-m", model])
    command.append(prompt)
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"{llm_command} failed")
    summary = _parse_llm_summary(result.stdout)
    if not _valid_summary(summary):
        raise RuntimeError(f"{llm_command} returned fewer than {MIN_SUMMARY_LINES} summary lines")
    return summary


def _valid_summary(summary: list[str]) -> bool:
    return len([line for line in summary if line.strip()]) >= MIN_SUMMARY_LINES


def _available_tags(knowledge_dir: Path) -> list[str]:
    tag_dir = knowledge_dir / "tag"
    if not tag_dir.exists():
        return []
    return sorted(path.relative_to(tag_dir).with_suffix("").as_posix() for path in tag_dir.rglob("*.md"))


def _guess_tags(markdown_path: Path, available_tags: list[str]) -> list[str]:
    text = markdown_path.read_text(encoding="utf-8").lower()
    keyword_tags = {
        "db": ["db", "database", "데이터베이스", "복제", "리플리카", "커넥션", "connection"],
        "architecture": ["architecture", "아키텍처", "설계", "구조", "분산"],
        "software": ["software", "소프트웨어", "json", "설정", "format", "포맷"],
        "programming-language": ["language", "언어", "json", "javascript", "자바스크립트"],
        "network": ["network", "네트워크", "http", "tcp"],
        "security": ["security", "보안", "인증", "인가"],
        "spring": ["spring", "jvm", "hikari", "jpa"],
        "monitor": ["monitor", "모니터", "로그", "metric", "메트릭"],
    }

    matches = []
    for tag in available_tags:
        tag_name = tag.split("/")[-1]
        keywords = keyword_tags.get(tag_name, [tag_name.replace("-", " ")])
        if any(keyword in text for keyword in keywords):
            matches.append(tag)
    return matches[:5] or available_tags[:1] or ["uncategorized"]


def _relative_original_md(markdown_path: Path) -> str:
    return f"../{markdown_path.as_posix()}"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="knowledge-scrapper")
    subparsers = parser.add_subparsers(dest="command", required=True)

    pending = subparsers.add_parser("pending", help="List output Markdown files without knowledge notes.")
    pending.add_argument("--output-dir", default="output")
    pending.add_argument("--knowledge-dir", default="knowledge")

    summarize = subparsers.add_parser(
        "summarize-output",
        help="Create a knowledge note from one output Markdown file using explicit summary fields.",
    )
    summarize.add_argument("output_markdown")
    summarize.add_argument("--title", required=True)
    summarize.add_argument("--topic", required=True)
    summarize.add_argument("--tag", action="append", required=True)
    summarize.add_argument("--summary", action="append", required=True)
    summarize.add_argument("--knowledge-dir", default="knowledge")
    summarize.add_argument("--original-url")

    summarize_pending = subparsers.add_parser(
        "summarize-pending",
        help="Create knowledge notes for multiple pending output files from a JSON plan.",
    )
    summarize_pending.add_argument("--plan", required=True)
    summarize_pending.add_argument("--knowledge-dir", default="knowledge")

    generate_plan = subparsers.add_parser(
        "generate-plan",
        help="Generate a draft JSON plan for all pending output Markdown files.",
    )
    generate_plan.add_argument("--plan", default="plans/pending-summary.json")
    generate_plan.add_argument("--output-dir", default="output")
    generate_plan.add_argument("--knowledge-dir", default="knowledge")
    generate_plan.add_argument("--llm", action="store_true", help="Use the llm CLI to draft summary lines.")
    generate_plan.add_argument("--llm-command", default="llm")
    generate_plan.add_argument("--model")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "pending":
        for path in list_unsummarized_outputs(args.output_dir, args.knowledge_dir):
            print(path)
        return 0

    if args.command == "summarize-output":
        if not _valid_summary(args.summary):
            print(f"summary must contain at least {MIN_SUMMARY_LINES} lines", file=sys.stderr)
            return 1
        markdown_path = Path(args.output_markdown)
        note_path = write_knowledge_note(
            title=args.title,
            topic=args.topic,
            original_url=args.original_url or _extract_url(markdown_path),
            original_md=_relative_original_md(markdown_path),
            summary=args.summary,
            tags=args.tag,
            output_dir=args.knowledge_dir,
        )
        print(note_path)
        return 0

    if args.command == "summarize-pending":
        plan_path = Path(args.plan)
        items = json.loads(plan_path.read_text(encoding="utf-8"))
        created = []
        for item in items:
            if not _valid_summary(item["summary"]):
                print(
                    f"{item['output_markdown']}: summary must contain at least {MIN_SUMMARY_LINES} lines",
                    file=sys.stderr,
                )
                return 1
            markdown_path = Path(item["output_markdown"])
            note_path = write_knowledge_note(
                title=item["title"],
                topic=item["topic"],
                original_url=item.get("original_url") or _extract_url(markdown_path),
                original_md=_relative_original_md(markdown_path),
                summary=item["summary"],
                tags=item["tags"],
                output_dir=args.knowledge_dir,
            )
            created.append(note_path)
            print(note_path)
        print(f"created={len(created)}")
        return 0

    if args.command == "generate-plan":
        knowledge_dir = Path(args.knowledge_dir)
        available_tags = _available_tags(knowledge_dir)
        items = []
        for markdown_path in list_unsummarized_outputs(args.output_dir, knowledge_dir):
            summary = (
                _llm_summary(markdown_path, llm_command=args.llm_command, model=args.model)
                if args.llm
                else _extract_summary_seed(markdown_path)
            )
            items.append(
                {
                    "output_markdown": str(markdown_path),
                    "title": _extract_title(markdown_path),
                    "topic": _extract_title(markdown_path),
                    "original_url": _extract_url(markdown_path),
                    "tags": _guess_tags(markdown_path, available_tags),
                    "summary": summary,
                }
            )

        plan_path = Path(args.plan)
        plan_path.parent.mkdir(parents=True, exist_ok=True)
        plan_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        print(plan_path)
        print(f"pending={len(items)}")
        return 0

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
