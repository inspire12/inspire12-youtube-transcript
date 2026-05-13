import argparse
import sys

from transcript_extractor import cli


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="knowledge-scrapper-harness")
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser("prepare", help="Generate a draft pending summary plan.")
    prepare.add_argument("--plan", default="plans/pending-summary.json")
    prepare.add_argument("--output-dir", default="output")
    prepare.add_argument("--knowledge-dir", default="knowledge")

    apply = subparsers.add_parser("apply", help="Apply a reviewed pending summary plan.")
    apply.add_argument("--plan", default="plans/pending-summary.json")
    apply.add_argument("--knowledge-dir", default="knowledge")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "prepare":
        exit_code = cli.main(
            [
                "generate-plan",
                "--plan",
                args.plan,
                "--output-dir",
                args.output_dir,
                "--knowledge-dir",
                args.knowledge_dir,
            ]
        )
        if exit_code == 0:
            print(f"review_plan={args.plan}")
            print(f"apply_command=uv run knowledge-scrapper-harness apply --plan {args.plan}")
        return exit_code

    if args.command == "apply":
        return cli.main(
            [
                "summarize-pending",
                "--plan",
                args.plan,
                "--knowledge-dir",
                args.knowledge_dir,
            ]
        )

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
