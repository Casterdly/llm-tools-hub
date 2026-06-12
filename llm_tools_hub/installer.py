"""Install tools from the catalog into Grok, Cursor, or local paths."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Optional

from .catalog import Tool


class Installer:
    GROK_SKILLS = Path.home() / ".grok" / "skills"
    CURSOR_SKILLS = Path.home() / ".cursor" / "skills"
    REPO_SKILLS = Path(__file__).resolve().parent.parent / "skills"
    BUNDLED_SKILLS = Path.home() / ".grok" / "skills"

    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run

    def install(self, tool: Tool, target: str = "grok", **vars: str) -> str:
        method = tool.install.get("method", "")
        if method == "skill":
            return self._install_skill(tool, target)
        if method == "npx":
            return self._run_or_print(tool.install_command(target, **vars))
        if method == "brew":
            return self._run_or_print(tool.install_command(target, **vars))
        if method == "git":
            return self._install_git(tool)
        if method == "script":
            return self._install_script(tool)
        return tool.install_command(target, **vars)

    def _install_script(self, tool: Tool) -> str:
        script = tool.install.get("script", "")
        hub = Path(__file__).resolve().parent.parent
        path = hub / script
        if not path.exists():
            raise FileNotFoundError(f"Setup script not found: {path}")
        cmd = f"bash {path}"
        if self.dry_run:
            return f"Would run: {cmd}"
        print(f"\n→ Running setup script:\n  {cmd}\n")
        subprocess.run(["bash", str(path)], check=False)
        return f"Ran {cmd}"

    def _install_skill(self, tool: Tool, target: str) -> str:
        raw_source = tool.install.get("source", "")
        if raw_source.startswith("repo:"):
            source_name = raw_source.replace("repo:", "")
            src = self.REPO_SKILLS / source_name
        else:
            source_name = raw_source.replace("bundled:", "")
            src = self.BUNDLED_SKILLS / source_name
        if not src.exists():
            raise FileNotFoundError(
                f"Skill '{source_name}' not found at {src}. "
                "For bundled Grok skills use bundled:<name>; for this hub use repo:<name>."
            )
        dest_root = self.GROK_SKILLS if target == "grok" else self.CURSOR_SKILLS
        dest = dest_root / (source_name if raw_source.startswith("repo:") else tool.id.replace("skill-", ""))
        if self.dry_run:
            return f"Would copy {src} → {dest}"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(src, dest)
        return f"Installed skill to {dest}"

    def _install_git(self, tool: Tool) -> str:
        path = tool.install.get("path", tool.id)
        cmd = tool.install_command("grok")
        if self.dry_run:
            return f"Would run setup: {cmd}"
        return f"Run manually: {cmd}  (path: {path})"

    def _run_or_print(self, command: str) -> str:
        if self.dry_run:
            return f"Would run: {command}"
        print(f"\n→ {command}\n")
        if command.startswith("grok mcp add"):
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                return f"Installed: {command}"
            return f"Failed ({result.returncode}): {result.stderr.strip() or result.stdout.strip()}"
        return command