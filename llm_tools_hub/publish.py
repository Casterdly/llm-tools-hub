"""Scaffold new catalog entries and PR submission packages."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from .catalog import CATALOG_PATH, load_catalog

SUBMISSIONS_DIR = Path(__file__).resolve().parent.parent / "submissions"
TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "templates" / "tool_submission.yaml"
PR_TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "templates" / "PULL_REQUEST_TEMPLATE.md"


_SLUG_RE = re.compile(r"^[a-z][a-z0-9-]{1,62}[a-z0-9]$")


@dataclass
class ToolDraft:
    id: str
    name: str
    type: str
    description: str
    license: str
    repo: str
    tags: List[str] = field(default_factory=list)
    targets: List[str] = field(default_factory=lambda: ["grok", "cursor"])
    grok_command: str = ""
    install_method: str = "npx"
    install_package: str = ""

    def to_catalog_entry(self) -> Dict[str, Any]:
        entry: Dict[str, Any] = {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "license": self.license,
            "description": self.description,
            "repo": self.repo,
            "tags": self.tags,
            "targets": self.targets,
            "install": {"method": self.install_method},
            "grok": {"command": self.grok_command},
            "cursor": {"command": self.grok_command.replace("grok mcp add ", "npx -y ")},
        }
        if self.install_package:
            entry["install"]["package"] = self.install_package
            if self.install_method == "npx":
                entry["install"]["requires"] = ["node"]
        return entry

    def validate(self) -> List[str]:
        errors = []
        if not _SLUG_RE.match(self.id):
            errors.append(f"id '{self.id}' must be lowercase slug (e.g. mcp-my-tool)")
        if not self.description.strip():
            errors.append("description is required")
        if not self.grok_command.strip():
            errors.append("grok_command is required")
        try:
            load_catalog().get(self.id)
            errors.append(f"id '{self.id}' already exists in catalog")
        except KeyError:
            pass
        return errors


def load_draft(path: Path) -> ToolDraft:
    with open(path) as f:
        raw = yaml.safe_load(f)
    return ToolDraft(
        id=raw["id"],
        name=raw["name"],
        type=raw.get("type", "mcp"),
        description=raw["description"],
        license=raw.get("license", "MIT"),
        repo=raw["repo"],
        tags=raw.get("tags", []),
        targets=raw.get("targets", ["grok", "cursor"]),
        grok_command=raw.get("grok_command", raw.get("grok", {}).get("command", "")),
        install_method=raw.get("install_method", raw.get("install", {}).get("method", "npx")),
        install_package=raw.get("install_package", raw.get("install", {}).get("package", "")),
    )


def scaffold_submission(draft: ToolDraft) -> Path:
    errors = draft.validate()
    if errors:
        raise ValueError("Draft invalid:\n  - " + "\n  - ".join(errors))

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = SUBMISSIONS_DIR / f"{draft.id}_{ts}"
    out.mkdir(parents=True, exist_ok=True)

    entry = draft.to_catalog_entry()
    with open(out / "tool_entry.yaml", "w") as f:
        yaml.dump(entry, f, default_flow_style=False, sort_keys=False)

    patch_lines = _catalog_patch_snippet(entry)
    (out / "catalog_patch.yaml").write_text(patch_lines)

    pr_body = _render_pr_body(draft, entry)
    (out / "PULL_REQUEST.md").write_text(pr_body)

    (out / "README.md").write_text(
        f"# Submission: {draft.name}\n\n"
        f"1. Fork https://github.com/connorteskey/llm-tools-hub\n"
        f"2. Append `tool_entry.yaml` to `catalog/tools.yaml`\n"
        f"3. Run `python -m llm_tools_hub generate-site`\n"
        f"4. Open PR with body from `PULL_REQUEST.md`\n"
    )
    return out


def _catalog_patch_snippet(entry: Dict[str, Any]) -> str:
    return (
        "# Append this block to catalog/tools.yaml\n\n"
        + yaml.dump([entry], default_flow_style=False, sort_keys=False)
    )


def _render_pr_body(draft: ToolDraft, entry: Dict[str, Any]) -> str:
    tags = ", ".join(f"`{t}`" for t in draft.tags)
    return f"""## Add tool: {draft.name}

**ID:** `{draft.id}`  
**Type:** {draft.type}  
**License:** {draft.license}  
**Repo:** {draft.repo}

### Description
{draft.description}

### Tags
{tags}

### Install (Grok)
```bash
{draft.grok_command}
```

### Checklist
- [ ] Tool is open source
- [ ] Install command tested locally
- [ ] `python -m llm_tools_hub generate-site` run
- [ ] No API keys committed

### Catalog entry
```yaml
{yaml.dump(entry, default_flow_style=False, sort_keys=False).strip()}
```
"""


def create_blank_submission(path: Path, tool_id: str, name: str) -> Path:
    TEMPLATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE_PATH.exists():
        TEMPLATE_PATH.write_text("""# Copy and fill in, then: python -m llm_tools_hub publish your_file.yaml
id: mcp-example
name: Example MCP Server
type: mcp
license: MIT
description: What this tool does for LLM agents.
repo: https://github.com/org/repo
tags: [example]
targets: [grok, cursor]
install_method: npx
install_package: "@scope/package"
grok_command: "grok mcp add example -- npx -y @scope/package"
""")
    path.mkdir(parents=True, exist_ok=True)
    dest = path / f"{tool_id}.yaml"
    draft = ToolDraft(
        id=tool_id,
        name=name,
        type="mcp",
        description="TODO: describe what this tool does",
        license="MIT",
        repo="https://github.com/ORG/REPO",
        tags=["todo"],
        grok_command=f"grok mcp add {tool_id.replace('mcp-', '')} -- npx -y @scope/package",
        install_package="@scope/package",
    )
    with open(dest, "w") as f:
        yaml.dump({
            "id": draft.id, "name": draft.name, "type": draft.type,
            "license": draft.license, "description": draft.description,
            "repo": draft.repo, "tags": draft.tags, "targets": draft.targets,
            "install_method": draft.install_method, "install_package": draft.install_package,
            "grok_command": draft.grok_command,
        }, f, default_flow_style=False, sort_keys=False)
    return dest