"""Load and query the open-source tools catalog."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

CATALOG_PATH = Path(__file__).resolve().parent.parent / "catalog" / "tools.yaml"


@dataclass
class Tool:
    id: str
    name: str
    type: str
    description: str
    license: str
    repo: str
    tags: List[str] = field(default_factory=list)
    targets: List[str] = field(default_factory=list)
    install: Dict[str, Any] = field(default_factory=dict)
    grok: Dict[str, str] = field(default_factory=dict)
    cursor: Dict[str, str] = field(default_factory=dict)
    env: List[Dict[str, Any]] = field(default_factory=list)
    docs: Optional[str] = None

    def install_command(self, target: str = "grok", **vars: str) -> str:
        block = getattr(self, target, None) or self.grok
        cmd = block.get("command", "")
        for key, val in vars.items():
            cmd = cmd.replace(f"{{{{{key}}}}}", val)
        return cmd

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "description": self.description,
            "license": self.license,
            "repo": self.repo,
            "tags": self.tags,
            "targets": self.targets,
            "install": self.install,
            "grok": self.grok,
            "cursor": self.cursor,
            "env": self.env,
            "docs": self.docs,
        }


class ToolCatalog:
    def __init__(self, tools: List[Tool], version: int = 1, updated: str = ""):
        self.tools = tools
        self.version = version
        self.updated = updated

    def get(self, tool_id: str) -> Tool:
        for t in self.tools:
            if t.id == tool_id:
                return t
        ids = ", ".join(t.id for t in self.tools)
        raise KeyError(f"Tool '{tool_id}' not found. Available: {ids}")

    def search(
        self,
        query: str = "",
        *,
        type_: Optional[str] = None,
        target: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> List[Tool]:
        q = query.lower()
        out = []
        for t in self.tools:
            if type_ and t.type != type_:
                continue
            if target and target not in t.targets:
                continue
            if tag and tag not in t.tags:
                continue
            if q:
                blob = " ".join([
                    t.id, t.name, t.description, " ".join(t.tags), t.type,
                ]).lower()
                if q not in blob:
                    continue
            out.append(t)
        return out

    def by_type(self) -> Dict[str, List[Tool]]:
        groups: Dict[str, List[Tool]] = {}
        for t in self.tools:
            groups.setdefault(t.type, []).append(t)
        return groups


def load_catalog(path: Optional[Path] = None) -> ToolCatalog:
    path = path or CATALOG_PATH
    with open(path) as f:
        raw = yaml.safe_load(f)
    tools = [Tool(**{k: v for k, v in item.items() if k != "id"}, id=item["id"]) for item in raw["tools"]]
    return ToolCatalog(tools, version=raw.get("version", 1), updated=raw.get("updated", ""))