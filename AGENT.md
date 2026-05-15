# AGENT Instructions

## URL Processing Is Mandatory

When the user sends a URL, do not stop after summarizing in chat. The project output is complete only when both files exist:

1. A source note under `output/`
2. An insight note under a domain knowledge directory using its `template/template.md`

Always first classify the URL:

- YouTube: `youtube.com`, `youtu.be`, YouTube Shorts
- Article: every other readable web page, blog post, LinkedIn post, documentation page, or public article

If the URL is inaccessible, create an `output/` access-status note explaining what was attempted and why the source body could not be read. Do not invent content.

## YouTube Workflow

For YouTube links:

1. Fetch the transcript.
   - Prefer the project MCP path when available.
   - If `youtube-transcript-api` fails, use a caption fallback such as `yt-dlp`.
   - Prefer Korean captions when available.
   - If Korean is unavailable, use the best available caption language and state that in the note.
2. Save the transcript/source note under `output/`.
   - Include title, channel, source URL, caption language/source, and transcript or a faithful transcript-derived source note.
   - Preserve enough source detail that the note can be re-summarized later.
3. Create a knowledge note under the right domain directory.
   - Use `knowledge-sw/` for software, engineering, architecture, infrastructure, data, AI implementation, and programming topics.
   - Use `knowledge-invest/` for company, market, sector, valuation, portfolio, and investment topics.
   - The note must use the shape of `<knowledge-dir>/template/template.md`.
   - It must include frontmatter: `title`, `topic`, `original_url`, `original_md`, `related_topic`, `interest`, `created_at`.
   - It must include sections: `## 정의`, `## 요약`, `## 인사이트`, `## 키워드 설명`, `## 관련 토픽`.
   - The content must be useful as a knowledge note, not merely a video recap.
   - Include practical insights, failure modes, tradeoffs, or engineering lessons when present.
   - Select relevant existing tags from `<knowledge-dir>/tag/**/*.md`.
   - `original_md` must point back to the generated `output/*.md`, usually as `../output/<file>.md`.

## Article Workflow

For non-YouTube articles:

1. Fetch and read the full page.
   - Identify the title, author/publisher when available, publish date when available, source URL, and full article body.
   - If browsing or direct fetch fails, try reasonable public metadata and indexed snippets.
   - If the body is still unavailable, create only an `output/` access-status note and say that the knowledge note was not created because the source could not be read.
2. Save the full source note under `output/`.
   - Include title, source URL, author/publisher/date when available.
   - Preserve the article body as sentence-separated Markdown.
   - Do not save only a summary when the source body is accessible.
3. Create a knowledge note under the right domain directory.
   - Use `knowledge-sw/` for software, engineering, architecture, infrastructure, data, AI implementation, and programming topics.
   - Use `knowledge-invest/` for company, market, sector, valuation, portfolio, and investment topics.
   - Use `<knowledge-dir>/template/template.md` format.
   - Include frontmatter: `title`, `topic`, `original_url`, `original_md`, `related_topic`, `interest`, `created_at`.
   - Include sections: `## 정의`, `## 요약`, `## 인사이트`, `## 키워드 설명`, `## 관련 토픽`.
   - The note should extract insight, principles, patterns, tradeoffs, and reusable lessons.
   - Select relevant existing tags from `<knowledge-dir>/tag/**/*.md`.
   - `original_md` must point back to the generated `output/*.md`, usually as `../output/<file>.md`.

## Knowledge Note Quality

The knowledge note is not a duplicate of `output/`.

It should answer:

- What is the core idea?
- Why does it matter?
- What should an engineer, operator, product person, or investor do differently after reading it?
- What are the important tradeoffs or failure modes?
- Which existing knowledge tags does it connect to?

Minimum quality bar:

- `## 요약` has at least 4 bullets.
- `## 인사이트` has concrete lessons or implications.
- `## 키워드 설명` defines important terms from the source.
- `## 관련 토픽` links or names the chosen tags.
- Avoid generic summaries that could apply to any article or video.

## File Naming

Use date-prefixed filenames.

Recommended:

```text
output/YYYYMMDD_<sanitized-title>.md
knowledge-sw/<searchable-korean-title>.md
knowledge-invest/<searchable-korean-title>.md
```

Use the current date from the session context for new files.

## Completion Checklist

Before final response for any URL task, verify:

- URL type was classified as YouTube or article.
- Required `output/*.md` file exists.
- Required domain knowledge note exists, unless the source body was inaccessible.
- The note follows `<knowledge-dir>/template/template.md`.
- `original_url` is the source URL.
- `original_md` links to the generated `output/*.md`.
- Related tags come from existing `<knowledge-dir>/tag/**/*.md`.
- The final response includes links to the created files.
