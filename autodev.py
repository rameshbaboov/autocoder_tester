import json, subprocess, sys, shutil, time
from pathlib import Path
from rich import print, box
from rich.table import Table
import yaml

from llm_providers import chat_once
from planning import plan_project
from generation import realize_plan
from buildrun import build_and_test
from fixer import autofix_loop
from utils import load_text

def main():
    cfg = yaml.safe_load(Path("config.yaml").read_text())
    inputs_dir = Path("inputs")
    req_file = next((p for p in inputs_dir.iterdir() if p.suffix in {".md",".txt"}), None)
    if not req_file:
        print("[red]No requirements file found in ./inputs[/red]")
        sys.exit(1)
    requirements = load_text(req_file)

    out_root = Path(cfg["project_root"]).resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    print("[bold cyan]Step 1: Planning[/bold cyan]")
    plan = plan_project(requirements, cfg)
    proj_dir = out_root / plan["project_name"]
    if proj_dir.exists():
        shutil.rmtree(proj_dir)
    proj_dir.mkdir(parents=True, exist_ok=True)

    Path(proj_dir / "plan.json").write_text(json.dumps(plan, indent=2))
    print(f"[green]Planned[/green]: {plan['project_name']} ({plan['language']}) → {proj_dir}")

    print("[bold cyan]Step 2: Code Generation[/bold cyan]")
    realize_plan(plan, requirements, proj_dir, cfg)

    print("[bold cyan]Step 3: Build & Test[/bold cyan]")
    success, report = build_and_test(plan, proj_dir, cfg)
    Path(proj_dir / "autodev-report.json").write_text(json.dumps(report, indent=2))

    if not success and cfg.get("autofix", {}).get("max_iterations", 0) > 0:
        print("[yellow]Initial tests failed. Entering auto-fix loop...[/yellow]")
        success, report = autofix_loop(plan, proj_dir, requirements, cfg, initial_report=report)
        Path(proj_dir / "autodev-report.json").write_text(json.dumps(report, indent=2))

    print_summary(report)
    print(f"\n[bold]Project ready at[/bold] {proj_dir}")

def print_summary(report):
    t = Table(title="AutoDev Summary", box=box.SIMPLE)
    t.add_column("Stage"); t.add_column("Status"); t.add_column("Notes")
    for row in report.get("stages", []):
        t.add_row(row.get("stage","?"), row.get("status","?"), (row.get("notes","") or "")[:120])
    print(t)
    print(f"Overall: {'✅ PASS' if report.get('success') else '❌ FAIL'}")

if __name__ == "__main__":
    main()
