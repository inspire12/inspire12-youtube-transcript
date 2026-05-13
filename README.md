
# Install Script 
```
uv sync
```

# Run MCP Server
```
uv run knowledge-scrapper-mcp
```

# Run Skill Commands
```
uv run knowledge-scrapper-harness prepare
uv run knowledge-scrapper-harness apply
uv run knowledge-scrapper pending
uv run knowledge-scrapper generate-plan --plan "plans/pending-summary.json"
uv run knowledge-scrapper summarize-output "output/file.md" --title "Title" --topic "topic" --tag db --summary "summary 1" --summary "summary 2" --summary "summary 3" --summary "summary 4"
uv run knowledge-scrapper summarize-pending --plan "plans/pending-summary.json"
```

# Add to Codex CLI
```
codex mcp add knowledge-scrapper -- uv --directory /Users/inspire12/Documents/workspace/playground/inspire12-youtube-transcript run knowledge-scrapper-mcp
```

MCP tool:
- `fetch_youtube_transcript(source, language="ko", translate=false, output_dir="output")`

# Skill and Harness

See [docs/knowledge-scrapper-skill-and-harness.md](docs/knowledge-scrapper-skill-and-harness.md).
