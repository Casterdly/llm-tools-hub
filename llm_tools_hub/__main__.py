#!/usr/bin/env python3
"""CLI: python -m llm_tools_hub [list|search|info|install|generate-site]"""
from __future__ import annotations

import argparse
import json
import sys
import webbrowser
from pathlib import Path

from .bundles import BundleInstaller, load_bundles
from .catalog import load_catalog
from .installer import Installer
from .publish import create_blank_submission, load_draft, scaffold_submission
from .site_gen import generate_site


def cmd_list(_: argparse.Namespace) -> None:
    cat = load_catalog()
    for t in cat.tools:
        print(f"  {t.id:<24} [{t.type:<6}]  {t.name}")


def cmd_search(args: argparse.Namespace) -> None:
    cat = load_catalog()
    hits = cat.search(args.query, type_=args.type, target=args.target, tag=args.tag)
    if not hits:
        print("No tools matched.")
        return
    for t in hits:
        print(f"\n{t.id} — {t.name} ({t.type})")
        print(f"  {t.description}")
        print(f"  tags: {', '.join(t.tags)}  targets: {', '.join(t.targets)}")


def cmd_info(args: argparse.Namespace) -> None:
    t = load_catalog().get(args.tool)
    print(json.dumps(t.to_dict(), indent=2))
    cmd = t.install_command(args.target, **(json.loads(args.vars) if args.vars else {}))
    print(f"\nInstall ({args.target}):\n  {cmd}")


def cmd_install(args: argparse.Namespace) -> None:
    t = load_catalog().get(args.tool)
    vars_ = json.loads(args.vars) if args.vars else {}
    result = Installer(dry_run=args.dry_run).install(t, target=args.target, **vars_)
    print(result)


def cmd_bundles(_: argparse.Namespace) -> None:
    for bid, bundle in load_bundles().items():
        print(f"\n{bid} — {bundle.name}")
        print(f"  {bundle.description}")
        print(f"  tools: {', '.join(bundle.tools)}")


def cmd_install_essentials(args: argparse.Namespace) -> None:
    extra = {}
    if args.path:
        extra["mcp-filesystem"] = {"path": args.path}
    BundleInstaller(dry_run=args.dry_run).install_bundle(
        args.bundle,
        target=args.target,
        extra_vars=extra or None,
    )
    if not args.dry_run:
        print("\n✓ Copy each command above into your terminal to complete MCP setup.")
        print("  Or run with --dry-run to preview first.")


def cmd_publish(args: argparse.Namespace) -> None:
    if args.scaffold:
        path = create_blank_submission(Path(args.output or "submissions"), args.scaffold, args.name or args.scaffold)
        print(f"Created draft: {path}")
        print(f"Edit it, then: python -m llm_tools_hub publish {path}")
        return
    if not args.file:
        print("Usage: python -m llm_tools_hub publish <submission.yaml>")
        print("   or: python -m llm_tools_hub publish --scaffold mcp-my-tool --name \"My Tool\"")
        sys.exit(1)
    draft = load_draft(Path(args.file))
    out = scaffold_submission(draft)
    print(f"\n✓ Submission package: {out}")
    print(f"  - tool_entry.yaml   (append to catalog/tools.yaml)")
    print(f"  - PULL_REQUEST.md   (PR body)")
    print(f"  - catalog_patch.yaml")


def cmd_generate_site(args: argparse.Namespace) -> None:
    path = generate_site()
    print(f"Generated {path}")
    if args.open:
        webbrowser.open(path.as_uri())


def main() -> None:
    p = argparse.ArgumentParser(description="Open-source LLM tools hub")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List all tools").set_defaults(func=cmd_list)

    sp = sub.add_parser("search", help="Search catalog")
    sp.add_argument("query", nargs="?", default="")
    sp.add_argument("--type", dest="type", default=None)
    sp.add_argument("--target", default=None)
    sp.add_argument("--tag", default=None)
    sp.set_defaults(func=cmd_search)

    sp = sub.add_parser("info", help="Tool details + install command")
    sp.add_argument("tool")
    sp.add_argument("--target", default="grok")
    sp.add_argument("--vars", default=None, help='JSON vars e.g. {"path":"/Users/me"}')
    sp.set_defaults(func=cmd_info)

    sp = sub.add_parser("install", help="Install a tool")
    sp.add_argument("tool")
    sp.add_argument("--target", default="grok")
    sp.add_argument("--vars", default=None)
    sp.add_argument("--dry-run", action="store_true")
    sp.set_defaults(func=cmd_install)

    sub.add_parser("bundles", help="List install bundles").set_defaults(func=cmd_bundles)

    sp = sub.add_parser("install-essentials", help="Install a tool bundle (default: essentials)")
    sp.add_argument("--bundle", default="essentials", choices=list(load_bundles().keys()))
    sp.add_argument("--target", default="grok")
    sp.add_argument("--path", default=None, help="Filesystem MCP root path")
    sp.add_argument("--dry-run", action="store_true")
    sp.set_defaults(func=cmd_install_essentials)

    sp = sub.add_parser("publish", help="Scaffold a new tool submission for PR")
    sp.add_argument("file", nargs="?", default=None, help="Filled submission YAML")
    sp.add_argument("--scaffold", default=None, help="Create blank draft by tool id")
    sp.add_argument("--name", default=None, help="Display name for --scaffold")
    sp.add_argument("--output", default="submissions")
    sp.set_defaults(func=cmd_publish)

    sp = sub.add_parser("generate-site", help="Build browse/download page")
    sp.add_argument("--open", action="store_true")
    sp.set_defaults(func=cmd_generate_site)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()