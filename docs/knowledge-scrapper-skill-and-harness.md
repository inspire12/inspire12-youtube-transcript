# knowledge-scrapper Skill and Harness

## 목적

`knowledge-scrapper`는 Codex CLI에서 유튜브 URL을 받아 지식 노트로 전환하기 위한 프로젝트 내 스킬/하네스 문서다.

작업 결과는 두 단계로 나눈다.

1. 원본 보존: 자막 원본을 `output/originals/`에 저장한다.
2. 지식화: 원본을 링크한 Markdown과 `knowledge/` 노트를 만든다.

원본 파일은 나중에 요약, 재분류, 재생성할 때 기준 데이터로 사용한다. 사람이 읽는 지식 노트는 요약과 태그를 중심으로 관리한다.

## Codex 사용 흐름

사용자는 Codex에 유튜브 URL을 준다.

```text
이 유튜브 URL을 knowledge-scrapper로 정리해줘: https://www.youtube.com/watch?v=...
```

Codex는 다음 순서로 처리한다.

1. MCP tool `fetch_youtube_transcript`를 호출한다.
2. 생성된 Markdown 경로와 원본 자막 경로를 확인한다.
3. 전사 내용을 읽고 핵심 주제를 추출한다.
4. `knowledge/tag/{type}/*.md`에 있는 기존 태그 중 관련 태그를 고른다.
5. `knowledge/template/template.md` 구조를 기준으로 `knowledge/` 아래에 요약 중심 노트를 만든다.
6. `knowledge/` 노트의 `original_md`에는 반드시 `output/`에 생성된 Markdown을 상대 경로로 연결한다.

현재 기본 태그 저장소는 `knowledge/tag/`이다. 태그 파일은 비어 있어도 링크 대상으로 사용한다.

## MCP 하네스

MCP 서버 실행:

```bash
uv run knowledge-scrapper-mcp
```

Codex CLI 등록:

```bash
codex mcp add knowledge-scrapper -- uv --directory /Users/inspire12/Documents/workspace/playground/inspire12-youtube-transcript run knowledge-scrapper-mcp
```

노출 tool:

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

## 명시 실행 Command

Codex가 스킬 흐름을 명시적으로 실행해야 할 때는 하네스 command를 우선 사용한다.

배치 요약 하네스:

```bash
uv run knowledge-scrapper-harness prepare
```

`prepare`는 pending output을 스캔해 `plans/pending-summary.json` 초안을 만든다. Codex는 이 plan을 검토하고 `title`, `topic`, `tags`, `summary`를 보정한다.

검토한 plan 적용:

```bash
uv run knowledge-scrapper-harness apply
```

`apply`는 검토된 `plans/pending-summary.json`을 읽어 `knowledge/*.md`를 생성한다.

저수준 command도 직접 사용할 수 있다.

미처리 output 목록 확인:

```bash
uv run knowledge-scrapper pending
```

특정 `output/*.md`를 `knowledge/*.md` 요약본으로 생성:

```bash
uv run knowledge-scrapper summarize-output "output/20260513_example.md" \
  --title "검색하기 쉬운 지식 제목" \
  --topic "core topic" \
  --tag db \
  --tag architecture \
  --summary "첫 번째 핵심 요약" \
  --summary "두 번째 핵심 요약" \
  --summary "세 번째 핵심 요약" \
  --summary "네 번째 핵심 요약"
```

이 command는 요약을 자동 생성하지 않는다. Codex가 `output/*.md` 본문을 읽고 `--title`, `--topic`, `--tag`, `--summary` 값을 만든 뒤 command를 호출한다.

pending 파일을 일괄 생성:

```bash
uv run knowledge-scrapper generate-plan --plan "plans/pending-summary.json"
uv run knowledge-scrapper summarize-pending --plan "plans/pending-summary.json"
```

`generate-plan`은 `pending` 목록을 읽어 JSON 초안을 만든다. 초안에는 제목, URL, 태그 추정치, 본문 첫 문장 기반 summary seed가 들어간다. Codex는 이 파일을 반드시 검토하고 요약 품질을 보정한 뒤 `summarize-pending`을 실행한다.

plan 파일은 JSON 배열이다.

```json
[
  {
    "output_markdown": "output/20260513_example.md",
    "title": "검색하기 쉬운 지식 제목",
    "topic": "core topic",
    "tags": ["db", "architecture"],
    "summary": [
      "첫 번째 핵심 요약",
      "두 번째 핵심 요약",
      "세 번째 핵심 요약",
      "네 번째 핵심 요약"
    ]
  }
]
```

`original_url`은 생략할 수 있다. 생략하면 command가 `output_markdown`의 `**URL:** ...` 줄에서 추출한다.

## 원본 저장 규칙

원본은 삭제하지 않는다.

`output/`에 생성되는 사람이 읽는 Markdown 파일명에는 날짜 prefix를 반드시 넣는다.

파일명 규칙:

```text
output/YYYYMMDD_<sanitized-title>.md
output/originals/YYYYMMDD_<sanitized-title>.<source-ext>
```

예:

```text
output/20260513_방금 쓴 글이 안 보입니다 (리드 레플리카의 함정).md
output/originals/20260513_배포 직후 발생하는 응답 지연을 해결하기 위한 여정 (feat. JVM 웜업).html
```

MCP tool이 `write_transcript_artifacts`를 사용하는 경우 기본 timestamp는 `YYYYMMDD_HHMMSS` 형식이다. Codex가 fallback이나 아티클 파싱을 직접 수행할 때도 최소 `YYYYMMDD_` prefix를 유지한다.

기본 MCP 경로는 `youtube-transcript-api`를 사용해 JSON 원본을 저장한다. 일부 영상은 자막 목록은 조회되지만 실제 fetch에서 빈 XML이 내려오는 경우가 있다. 이 경우 Codex는 `yt-dlp` fallback을 사용해 `json3` 원본을 저장한다.

fallback 예:

```bash
uv run --with yt-dlp yt-dlp \
  --skip-download \
  --write-auto-subs \
  --sub-langs ko \
  --sub-format json3 \
  -o 'output/originals/%(id)s.%(ext)s' \
  'https://www.youtube.com/watch?v=...'
```

## 지식 노트 형식

지식 노트는 `knowledge/template/template.md` 형식을 따른다.

필수 필드:

- `title`: 사람이 읽는 제목
- `topic`: 핵심 주제
- `original_url`: 유튜브 URL
- `original_md`: 전사 Markdown 링크
- `related_topic`: `knowledge/tag/*.md` 링크

본문 섹션:

- `## 정의`
- `## 요약`
- `## 인사이트`
- `## 키워드 설명`
- `## 관련 토픽`

요약은 4개 이상의 bullet로 작성한다. 태그는 가능한 기존 파일명을 사용한다. 예: `db`, `architecture`, `network`, `security`, `spring`.

## 지식 요약 생성 규칙

`knowledge/` 요약본은 다음 세 가지를 모두 참조해서 만든다.

1. `knowledge/template/template.md`: frontmatter와 본문 섹션 구조
2. `knowledge/tag/*.md`: `related_topic`에 넣을 태그 후보
3. `output/*.md`: 원본 링크와 전사/아티클 본문

생성 절차:

1. `output/*.md` 상단의 `URL`, `원본` 링크, 제목을 확인한다.
2. `output/*.md` 본문을 읽고 핵심 주제와 요약 bullet을 작성한다.
3. `knowledge/tag/`의 파일명 중 관련 태그를 2-5개 고른다.
4. `knowledge/template/template.md` 구조를 유지해 `knowledge/<요약 제목>.md`를 생성한다.
5. `original_md`에는 `../output/<파일명>.md` 형태로 `output` Markdown을 연결한다.
6. `related_topic`에는 `"[tag-name.md](tag/tag-name.md)"` 형태로 태그 파일을 연결한다.

예:

```yaml
---
title: JSON이 주석을 지원하지 않는 이유
topic: JSON design and comments
original_url: https://www.youtube.com/shorts/hpkHAb7tebA
original_md: ../output/20260513_(썸네일생성 재업로드)설정 파일인데 주석도 못 달아요! (JSON의 설계).md
related_topic:
  - "[programming-language.md](tag/programming-language.md)"
  - "[software.md](tag/software.md)"
  - "[cs.md](tag/cs.md)"
---
```

## output 일괄 요약 규칙

사용자가 `output에 있는 것을 일괄적으로 knowledge로 옮겨줘`처럼 요청하면 배치 요약 모드로 처리한다.

배치 대상:

1. `output/*.md`만 대상으로 한다.
2. `output/originals/*`는 직접 요약하지 않는다. 원본은 `output/*.md`의 `원본` 링크로만 참조한다.
3. 이미 `knowledge/*.md`의 `original_md`에 연결된 `output/*.md`는 건너뛴다.

미처리 목록은 코드에서 다음 유틸리티로 확인한다.

```python
from transcript_extractor.knowledge_notes import list_unsummarized_outputs

pending = list_unsummarized_outputs("output", "knowledge")
```

각 pending 파일마다 다음 절차를 반복한다.

1. `uv run knowledge-scrapper generate-plan --plan plans/pending-summary.json`을 실행한다.
2. 생성된 plan JSON의 각 항목을 열어 `output/*.md` 본문과 비교한다.
3. `title`, `topic`, `tags`, `summary`를 지식 노트로 쓸 수 있는 품질로 수정한다.
4. `uv run knowledge-scrapper summarize-pending --plan plans/pending-summary.json`을 실행한다.
5. command가 `knowledge/template/template.md` 구조에 맞춰 요약 노트를 만든다.
6. `original_md`는 반드시 `../output/<pending 파일명>` 형태로 생성된다.
7. 작업 후 다시 `uv run knowledge-scrapper pending`을 실행해 남은 파일이 있는지 확인한다.

요약 품질 기준:

- 4개 이상의 bullet로 핵심 내용을 압축한다.
- 단순 전사 반복이 아니라 “왜 중요한지”가 드러나게 쓴다.
- 제목은 원본 제목을 그대로 복사하기보다 검색하기 쉬운 지식 제목으로 바꾼다.
- 태그는 새 파일을 만들기 전에 기존 `knowledge/tag/*.md`를 우선 사용한다.

## 테스트 하네스

전체 검증:

```bash
uv run pytest
```

검증 범위:

- `tests/test_artifacts.py`: 원본 파일 저장과 Markdown 원본 링크 검증
- `tests/test_mcp_server.py`: MCP tool 함수가 산출물 경로를 반환하는지 검증
- `tests/test_knowledge_notes.py`: `knowledge/` 노트가 태그와 요약을 포함하는지 검증

## 현재 한계

태그와 요약 생성은 아직 완전 자동 분류기가 아니라 Codex가 전사 내용을 읽고 작성하는 방식이다. 안정적인 자동화를 원하면 다음 단계에서 `summarize_to_knowledge` MCP tool을 추가해 `summary`, `tags`, `topic`을 명시 입력으로 받아 `knowledge/` 노트를 생성하게 만든다.
