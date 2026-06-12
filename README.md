# LLM Tools Hub

Open-source catalog of tools that plug into LLM agents — MCP servers, skills, CLIs, and plugins. Browse on a local page, copy install commands, or install from the CLI.

Built for **local-first** setups (Grok, Cursor, Ollama, Jarvis).

## Quick start

```bash
cd llm-tools-hub
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# One-command essentials (filesystem + memory + fetch)
python -m llm_tools_hub install-essentials --path ~/projects

# Browse the catalog in your browser
python -m llm_tools_hub generate-site --open

# List / search / install
python -m llm_tools_hub list
python -m llm_tools_hub bundles
python -m llm_tools_hub search trading
python -m llm_tools_hub install skill-trading-lab --target grok
python -m llm_tools_hub install mcp-memory
```

## Install bundles

```bash
python -m llm_tools_hub bundles
python -m llm_tools_hub install-essentials                    # filesystem + memory + fetch
python -m llm_tools_hub install-essentials --bundle research  # + brave search + thinking
python -m llm_tools_hub install-essentials --bundle dev         # + github + sqlite
python -m llm_tools_hub install-essentials --dry-run          # preview commands
```

## What's in the catalog

| Type | Examples |
|------|----------|
| **MCP** | Filesystem, Memory, SQLite, Fetch, Brave Search, Puppeteer, GitHub |
| **Skills** | Word, Excel, PowerPoint document skills |
| **CLI** | Ollama (local LLMs) |
| **Plugins** | Jarvis Mac Sidecar |
| **Skills** | Trading Strategy Lab (rule-based perp backtester) |

## Add a new tool

Edit `catalog/tools.yaml`:

```yaml
  - id: my-tool
    name: My Tool
    type: mcp
    license: MIT
    description: What it does for the LLM.
    repo: https://github.com/you/my-tool
    tags: [custom]
    targets: [grok, cursor]
    install:
      method: npx
      package: "@your-scope/my-tool"
    grok:
      command: "grok mcp add my-tool -- npx -y @your-scope/my-tool"
```

Then rebuild the page:

```bash
python -m llm_tools_hub generate-site
```

## Grok MCP install example

```bash
# Filesystem access for a project folder
grok mcp add filesystem -- npx -y @modelcontextprotocol/server-filesystem ~/projects

# Persistent memory across sessions
grok mcp add memory -- npx -y @modelcontextprotocol/server-memory
```

## Publish to GitHub

```bash
cd llm-tools-hub
git init
git add .
git commit -m "Initial release: LLM tools catalog"
# Create repo at github.com/new (name: llm-tools-hub), then:
git remote add origin https://github.com/YOUR_USER/llm-tools-hub.git
git branch -M main
git push -u origin main
```

Enable **GitHub Pages** on the `main` branch, folder `/site`, to host the browse page publicly.

## Project layout

```
llm-tools-hub/
├── catalog/
│   ├── tools.yaml        # Tool registry
│   └── bundles.yaml      # Install bundles
├── skills/trading-lab/   # Bundled skills
├── site/index.html       # Generated browse page
├── llm_tools_hub/        # Python package
└── README.md
```