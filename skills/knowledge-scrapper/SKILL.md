---
name: knowledge-scrapper
description: Use this when the user gives a YouTube URL, YouTube Shorts URL, article URL, or asks to convert pending output Markdown into domain knowledge notes in this repository. The skill stores immutable source notes under output/, then creates LLM-authored knowledge notes under knowledge-sw/ or knowledge-invest/ through the knowledge-scrapper MCP tools.
---

# Knowledge Scrapper

## Core Contract

For every readable URL, finish with both artifacts:

- `output/*.md`: source note with original URL and enough source text to re-process later
- `knowledge-sw/*.md` or `knowledge-invest/*.md`: knowledge note linked back with `original_md`

Do not stop at a chat summary. If the source cannot be read, create only an `output/` access-status note and explain why no knowledge note was created.

## Domain Selection

- Use `knowledge-sw/` for software, engineering, architecture, infrastructure, data, AI implementation, JVM, backend, programming language, security, and operations topics.
- Use `knowledge-invest/` for company, market, sector, valuation, portfolio, macro, financials, moat, risk, and investment topics.

Before choosing tags, call `list_available_tags(knowledge_dir=...)` and prefer existing tags.

## URL Workflow

1. Classify the URL as YouTube or article.
2. For YouTube, call `fetch_youtube_transcript(source, language="ko", output_dir="output")`.
3. For articles, fetch/read the full page and create a date-prefixed `output/YYYYMMDD_<title>.md` source note.
4. Read the generated `output/*.md`.
5. Generate LLM fields for the knowledge note:
   - `title`: searchable Korean title
   - `topic`: concise topic phrase
   - `tags`: existing tag names from the selected domain
   - `summary`: at least 4 concrete bullets
   - `definition`: core concept definition
   - `insights`: practical lessons, implications, tradeoffs, or failure modes
   - `keywords`: `term: explanation` entries
   - `related_topics`: chosen tags or adjacent concepts
   - `interest`: `high`, `medium`, or `low`
   - `created_at`: current session date
6. Call `create_knowledge_note(...)` with the selected `knowledge_dir`.
7. Verify `original_url`, `original_md`, frontmatter, and the required sections exist.

## Pending Output Workflow

1. Call `list_pending_outputs(output_dir="output", knowledge_dir=...)` for the selected domain.
2. For each pending file, read the source note, generate the LLM fields, and call `create_knowledge_note(...)`.
3. Re-run `list_pending_outputs` to confirm no intended file remains pending.

## Quality Bar

The knowledge note must follow the selected domain template and include:

- Frontmatter: `title`, `topic`, `original_url`, `original_md`, `related_topic`, `interest`, `created_at`
- Sections: `## 정의`, `## 요약`, `## 인사이트`, `## 키워드 설명`, `## 관련 토픽`
- `## 요약`: at least 4 bullets
- `## 인사이트`: non-generic lessons tied to the source
- `## 키워드 설명`: terms that make the note reusable later

Use `docs/mcp-workflow.md` for the exact MCP tool contract when changing code or tests.
