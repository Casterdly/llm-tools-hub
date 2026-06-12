"""Install bundles — groups of tools from catalog/bundles.yaml."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from .catalog import ToolCatalog, load_catalog
from .installer import Installer

BUNDLES_PATH = Path(__file__).resolve().parent.parent / "catalog" / "bundles.yaml"


@dataclass
class Bundle:
    id: str
    name: str
    description: str
    tools: List[str]
    vars: Dict[str, Dict[str, str]] = field(default_factory=dict)


def load_bundles(path: Optional[Path] = None) -> Dict[str, Bundle]:
    path = path or BUNDLES_PATH
    with open(path) as f:
        raw = yaml.safe_load(f)
    out = {}
    for bid, data in raw.get("bundles", {}).items():
        out[bid] = Bundle(id=bid, **data)
    return out


def _resolve_vars(vars_: Dict[str, str]) -> Dict[str, str]:
    home = str(Path.home())
    return {k: v.replace("{{home}}", home) for k, v in vars_.items()}


class BundleInstaller:
    def __init__(self, catalog: Optional[ToolCatalog] = None, dry_run: bool = False):
        self.catalog = catalog or load_catalog()
        self.installer = Installer(dry_run=dry_run)
        self.dry_run = dry_run

    def install_bundle(
        self,
        bundle_id: str,
        *,
        target: str = "grok",
        extra_vars: Optional[Dict[str, Dict[str, str]]] = None,
    ) -> List[str]:
        bundles = load_bundles()
        if bundle_id not in bundles:
            available = ", ".join(bundles)
            raise KeyError(f"Unknown bundle '{bundle_id}'. Available: {available}")

        bundle = bundles[bundle_id]
        results = []
        print(f"\n=== {bundle.name} ===")
        print(f"  {bundle.description}")
        print(f"  Installing {len(bundle.tools)} tools for {target}...\n")

        for tool_id in bundle.tools:
            tool = self.catalog.get(tool_id)
            tool_vars = _resolve_vars(bundle.vars.get(tool_id, {}))
            if extra_vars and tool_id in extra_vars:
                tool_vars.update(extra_vars[tool_id])
            print(f"--- {tool.name} ({tool_id}) ---")
            result = self.installer.install(tool, target=target, **tool_vars)
            print(f"  {result}")
            results.append(result)
            print()

        return results