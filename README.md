# knowledge-scrapper

MCP 기반 URL-to-knowledge 노트 생성 도구.

이 프로젝트는 명시 실행 command를 제공하지 않는다. Codex는 MCP tool만 호출하고, 제목, 주제, 태그, 요약 같은 콘텐츠 판단은 LLM이 만든다. MCP 서버는 원본과 LLM 생성 결과를 파일로 저장하는 역할만 맡는다.

## Install

```bash
uv sync
```

## Run MCP Server

```bash
uv run knowledge-scrapper-mcp
```

## Add to Codex CLI

```bash
codex mcp add knowledge-scrapper -- uv --directory /Users/inspire12/Documents/workspace/playground/inspire12-youtube-transcript run knowledge-scrapper-mcp
```

## MCP Tools

### `fetch_youtube_transcript`

YouTube 자막 원본과 읽기용 Markdown을 저장한다.

```text
fetch_youtube_transcript(source, language="ko", translate=false, output_dir="output")
```

### `list_pending_outputs`

아직 지식 노트로 정리되지 않은 `output/*.md` 파일을 반환한다.

```text
list_pending_outputs(output_dir="output", knowledge_dir="knowledge-sw")
```

### `list_available_tags`

지식 디렉터리의 기존 태그 목록을 반환한다.

```text
list_available_tags(knowledge_dir="knowledge-sw")
```

### `create_knowledge_note`

LLM이 생성한 제목, 주제, 태그, 요약, 정의, 인사이트, 키워드 설명을 받아 지식 노트를 저장한다.

```text
create_knowledge_note(output_markdown, title, topic, tags, summary, knowledge_dir="knowledge-sw", original_url=null, interest="medium", created_at=null, definition="", insights=null, keywords=null, related_topics=null)
```

## Workflow

1. Codex가 URL을 받는다.
2. MCP가 원본과 `output/*.md`를 저장한다.
3. LLM이 `output/*.md`를 읽고 도메인, 기존 태그, `title`, `topic`, `tags`, `summary`, `definition`, `insights`, `keywords`를 생성한다.
4. MCP가 LLM 생성 결과를 `knowledge-sw/*.md` 또는 `knowledge-invest/*.md`로 저장한다.

Batch 정리는 `list_pending_outputs`로 대상 목록을 얻은 뒤 각 파일마다 LLM 생성 결과를 `create_knowledge_note`로 저장한다.

## Content Policy

- 콘텐츠 생성은 모두 LLM을 통한다.
- MCP 서버는 콘텐츠를 추론하지 않고 저장한다.
- 원본은 `output/originals/`에 보존한다.
- 사람이 읽는 원본 Markdown은 `output/`에 둔다.
- 지식 노트는 `knowledge-sw/template/template.md` 또는 `knowledge-invest/template/template.md` 구조를 따른다.
- `summary`는 4개 이상의 bullet이어야 한다.

## Skill

Codex용 repo-local skill은 [skills/knowledge-scrapper/SKILL.md](skills/knowledge-scrapper/SKILL.md)에 있다. 이 skill은 MCP tool을 사용해 URL을 `output/` 원본과 도메인별 지식 노트로 완성하는 절차를 정의한다.

## Docs

상세 운영 규칙은 [docs/mcp-workflow.md](docs/mcp-workflow.md)를 참고한다.

## Test

```bash
uv run pytest
```
