# MCP Workflow

## Scope

`knowledge-scrapper`는 URL과 원본 콘텐츠를 `output/` Markdown과 도메인별 지식 노트로 정리하는 MCP 서버다.

이 프로젝트의 원칙은 단순하다.

- 명시 실행 command는 제공하지 않는다.
- Codex는 MCP tool만 호출한다.
- 콘텐츠 생성은 LLM이 담당한다.
- MCP 서버는 원본과 LLM 생성 결과를 저장한다.

## Data Flow

```text
URL
  -> MCP fetch tool
  -> output/originals/* 원본 저장
  -> output/*.md 읽기용 원본 Markdown 저장
  -> LLM이 domain/title/topic/tags/summary/definition/insights/keywords 생성
  -> MCP create_knowledge_note
  -> knowledge-sw/*.md 또는 knowledge-invest/*.md 지식 노트 저장
```

웹 아티클처럼 `fetch_youtube_transcript`가 처리하지 않는 소스는 Codex가 별도 fetch 단계로 `output/*.md`를 만든다. 이후 지식 노트 저장은 동일하게 `create_knowledge_note`를 사용한다.

## Tools

### `fetch_youtube_transcript`

YouTube 자막을 가져와 원본 JSON과 읽기용 Markdown을 저장한다.

```text
fetch_youtube_transcript(source, language="ko", translate=false, output_dir="output")
```

반환값:

```json
{
  "video_id": "...",
  "markdown_path": "output/....md",
  "original_path": "output/originals/....json"
}
```

주의:

- 이 tool은 지식 노트 제목, 태그, 요약을 만들지 않는다.
- 기본 구현은 `youtube-transcript-api`를 사용한다.
- 자막 fetch가 실패하면 Codex가 fallback으로 `output/*.md`와 `output/originals/*`를 만들 수 있다.
- fallback 이후에도 지식 노트 저장은 `create_knowledge_note`를 사용한다.

### `list_pending_outputs`

아직 지식 노트로 연결되지 않은 `output/*.md` 파일을 반환한다.

```text
list_pending_outputs(output_dir="output", knowledge_dir="knowledge-sw")
```

반환값:

```json
{
  "pending": ["output/source.md"]
}
```

판정 기준:

- `output/*.md`만 대상으로 한다.
- `output/originals/*`는 직접 요약하지 않는다.
- `<knowledge-dir>/**/*.md`의 `original_md`에 이미 연결된 파일은 제외한다.

### `list_available_tags`

지식 디렉터리의 기존 태그 목록을 반환한다.

```text
list_available_tags(knowledge_dir="knowledge-sw")
```

반환값:

```json
{
  "tags": ["architecture", "db", "sector/software"]
}
```

### `create_knowledge_note`

LLM이 만든 콘텐츠 필드를 받아 지식 노트를 저장한다.

```text
create_knowledge_note(
  output_markdown,
  title,
  topic,
  tags,
  summary,
  knowledge_dir="knowledge-sw",
  original_url=null,
  interest="medium",
  created_at=null,
  definition="",
  insights=null,
  keywords=null,
  related_topics=null
)
```

입력 규칙:

- `output_markdown`: 원본 Markdown 경로
- `title`: LLM이 만든 검색하기 쉬운 제목
- `topic`: LLM이 만든 핵심 주제
- `tags`: LLM이 고른 기존 태그 파일명 목록
- `summary`: LLM이 만든 4개 이상의 요약 bullet
- `original_url`: 생략하면 `output_markdown`의 `**URL:** ...` 줄에서 추출한다.
- `definition`: 핵심 개념을 설명하는 짧은 정의
- `insights`: 실무적 교훈, 적용점, 실패 모드, 트레이드오프 목록
- `keywords`: `용어: 설명` 형태의 키워드 설명 목록
- `related_topics`: 본문 `## 관련 토픽`에 넣을 태그명 또는 관련 주제 목록

반환값:

```json
{
  "knowledge_path": "knowledge-sw/title.md"
}
```

## Codex Usage

단일 URL 처리:

1. URL이 YouTube이면 `fetch_youtube_transcript`를 호출한다.
2. 생성된 `markdown_path`를 읽는다.
3. `list_available_tags`로 적절한 도메인의 기존 태그를 확인한다.
4. LLM이 지식 노트용 `title`, `topic`, `tags`, `summary`, `definition`, `insights`, `keywords`, `related_topics`를 만든다.
5. `create_knowledge_note`를 호출한다.
6. 생성된 `knowledge_path`를 사용자에게 알려준다.

일괄 처리:

1. `list_pending_outputs`를 호출한다.
2. 각 pending Markdown을 읽는다.
3. LLM이 각 파일의 `title`, `topic`, `tags`, `summary`, `definition`, `insights`, `keywords`, `related_topics`를 만든다.
4. 각 파일마다 `create_knowledge_note`를 호출한다.
5. 다시 `list_pending_outputs`를 호출해 남은 파일을 확인한다.

## File Rules

원본은 삭제하지 않는다.

권장 파일명:

```text
output/YYYYMMDD_<sanitized-title>.md
output/originals/YYYYMMDD_<sanitized-title>.<source-ext>
```

`fetch_youtube_transcript`가 만드는 기본 파일명은 `YYYYMMDD_HHMMSS_<title>` 형식이다.

## Knowledge Note Format

지식 노트는 도메인별 템플릿 형식을 따른다.

- `knowledge-sw/template/template.md`: 소프트웨어/엔지니어링 지식
- `knowledge-invest/template/template.md`: 투자/산업/기업 지식

필수 frontmatter:

- `title`
- `topic`
- `original_url`
- `original_md`
- `related_topic`
- `interest`
- `created_at`

필수 본문 섹션:

- `## 정의`
- `## 요약`
- `## 인사이트`
- `## 키워드 설명`
- `## 관련 토픽`

요약 품질 기준:

- 4개 이상의 bullet을 쓴다.
- 원문 반복보다 “왜 중요한지”를 드러낸다.
- 제목은 검색하기 쉬운 지식 제목으로 만든다.
- 태그는 새 파일을 만들기 전에 기존 `<knowledge-dir>/tag/**/*.md`를 우선 사용한다.

## Repository Surface

실행 entrypoint는 MCP 서버 하나만 유지한다.

```toml
[project.scripts]
knowledge-scrapper-mcp = "transcript_extractor.mcp_server:main"
```

CLI, harness, batch command는 프로젝트 표면에 두지 않는다. 필요한 작업은 MCP tool로 추가한다.

## Verification

전체 테스트:

```bash
uv run pytest
```

주요 테스트:

- `tests/test_artifacts.py`: 원본 저장과 Markdown 링크
- `tests/test_mcp_server.py`: MCP tool 반환값과 지식 노트 생성
- `tests/test_knowledge_notes.py`: 지식 노트 형식
