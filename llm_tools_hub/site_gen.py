"""Generate static browse-and-download page from catalog."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from .catalog import load_catalog

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
DOCS_DIR = ROOT / "docs"


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>LLM Tools Hub — Open Source Tools for AI Agents</title>
  <style>
    :root {
      --bg: #0d1117; --surface: #161b22; --border: #30363d;
      --text: #e6edf3; --muted: #8b949e; --accent: #58a6ff;
      --green: #3fb950; --tag: #1f3d2a;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
           background: var(--bg); color: var(--text); line-height: 1.5; }
    header { padding: 2rem 1.5rem 1rem; border-bottom: 1px solid var(--border); }
    h1 { font-size: 1.75rem; font-weight: 600; }
    .subtitle { color: var(--muted); margin-top: 0.25rem; }
    .controls { display: flex; gap: 0.75rem; flex-wrap: wrap; padding: 1rem 1.5rem;
                border-bottom: 1px solid var(--border); background: var(--surface); }
    input, select { background: var(--bg); border: 1px solid var(--border); color: var(--text);
                    padding: 0.5rem 0.75rem; border-radius: 6px; font-size: 0.9rem; }
    input { flex: 1; min-width: 200px; }
    main { padding: 1.5rem; max-width: 1100px; margin: 0 auto; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
            padding: 1.25rem; display: flex; flex-direction: column; gap: 0.75rem; }
    .card h2 { font-size: 1.1rem; }
    .type { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.05em;
            color: var(--accent); font-weight: 600; }
    .desc { color: var(--muted); font-size: 0.9rem; flex: 1; }
    .tags { display: flex; flex-wrap: wrap; gap: 0.35rem; }
    .tag { background: var(--tag); color: var(--green); font-size: 0.7rem;
           padding: 0.15rem 0.5rem; border-radius: 999px; }
    .targets { font-size: 0.75rem; color: var(--muted); }
    .install { background: var(--bg); border: 1px solid var(--border); border-radius: 6px;
               padding: 0.75rem; font-family: ui-monospace, monospace; font-size: 0.75rem;
               word-break: break-all; position: relative; }
    .btn { background: var(--accent); color: #000; border: none; padding: 0.4rem 0.8rem;
           border-radius: 6px; cursor: pointer; font-size: 0.8rem; font-weight: 600; }
    .btn:hover { opacity: 0.9; }
    .btn-row { display: flex; gap: 0.5rem; flex-wrap: wrap; }
    .btn-ghost { background: transparent; color: var(--accent); border: 1px solid var(--border); }
    .hidden { display: none !important; }
    footer { text-align: center; padding: 2rem; color: var(--muted); font-size: 0.8rem; }
    .toast { position: fixed; bottom: 1.5rem; right: 1.5rem; background: var(--green);
             color: #000; padding: 0.6rem 1rem; border-radius: 6px; font-weight: 600;
             opacity: 0; transition: opacity 0.2s; pointer-events: none; }
    .toast.show { opacity: 1; }
  </style>
</head>
<body>
  <header>
    <h1>LLM Tools Hub</h1>
    <p class="subtitle">Open-source tools that plug into Grok, Cursor, Claude, and other LLM agents. Local-first. Download and install from one page.</p>
  </header>
  <div class="controls">
    <input type="search" id="search" placeholder="Search tools (filesystem, memory, github…)">
    <select id="type-filter">
      <option value="">All types</option>
      <option value="mcp">MCP servers</option>
      <option value="skill">Skills</option>
      <option value="cli">CLI tools</option>
      <option value="plugin">Plugins</option>
    </select>
    <select id="target-filter">
      <option value="">All targets</option>
      <option value="grok">Grok</option>
      <option value="cursor">Cursor</option>
      <option value="claude">Claude</option>
    </select>
  </div>
  <main>
    <div class="grid" id="grid"></div>
  </main>
  <footer>Open source catalog · <a href="https://modelcontextprotocol.io" style="color:var(--accent)">MCP spec</a> · Run <code>python -m llm_tools_hub generate-site</code> to rebuild</footer>
  <div class="toast" id="toast">Copied!</div>
  <script>
    const TOOLS = __TOOLS_JSON__;
    const grid = document.getElementById('grid');
    const search = document.getElementById('search');
    const typeFilter = document.getElementById('type-filter');
    const targetFilter = document.getElementById('target-filter');
    const toast = document.getElementById('toast');

    function showToast() {
      toast.classList.add('show');
      setTimeout(() => toast.classList.remove('show'), 1500);
    }

    function copy(text) {
      navigator.clipboard.writeText(text).then(showToast);
    }

    function render() {
      const q = search.value.toLowerCase();
      const type = typeFilter.value;
      const target = targetFilter.value;
      grid.innerHTML = '';
      TOOLS.filter(t => {
        if (type && t.type !== type) return false;
        if (target && !t.targets.includes(target)) return false;
        if (q) {
          const blob = (t.id + t.name + t.description + t.tags.join(' ')).toLowerCase();
          if (!blob.includes(q)) return false;
        }
        return true;
      }).forEach(t => {
        const cmd = (t.grok && t.grok.command) || '';
        const card = document.createElement('article');
        card.className = 'card';
        card.innerHTML = `
          <div class="type">${t.type}</div>
          <h2>${t.name}</h2>
          <p class="desc">${t.description}</p>
          <div class="tags">${t.tags.map(tag => `<span class="tag">${tag}</span>`).join('')}</div>
          <div class="targets">Works with: ${t.targets.join(', ')} · ${t.license}</div>
          <div class="install">${cmd || 'See repo for install instructions'}</div>
          <div class="btn-row">
            <button class="btn" data-copy="${cmd.replace(/"/g, '&quot;')}">Copy install</button>
            <a class="btn btn-ghost" href="${t.repo.startsWith('http') ? t.repo : '#'}" target="_blank" rel="noopener">Source</a>
          </div>`;
        grid.appendChild(card);
      });
      grid.querySelectorAll('[data-copy]').forEach(btn => {
        btn.addEventListener('click', () => copy(btn.dataset.copy));
      });
    }

    search.addEventListener('input', render);
    typeFilter.addEventListener('change', render);
    targetFilter.addEventListener('change', render);
    render();
  </script>
</body>
</html>
"""


def generate_site(out_dir: Optional[Path] = None) -> Path:
    catalog = load_catalog()
    tools_json = json.dumps([t.to_dict() for t in catalog.tools], indent=2)
    html = HTML_TEMPLATE.replace("__TOOLS_JSON__", tools_json)
    out = out_dir or SITE_DIR
    out.mkdir(parents=True, exist_ok=True)
    index = out / "index.html"
    index.write_text(html)
    if out == SITE_DIR:
        DOCS_DIR.mkdir(parents=True, exist_ok=True)
        (DOCS_DIR / "index.html").write_text(html)
    return index