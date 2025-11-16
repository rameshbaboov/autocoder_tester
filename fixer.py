import json
from pathlib import Path
from llm_providers import chat_once
from utils import run_cmd, read_text_safely

PATCH_PROMPT = """You're a senior engineer. Tests failed. Propose minimal patches.

Return a JSON object: {"patches":[{"path":"<file>","full_text":"<complete new file text>"}]}
Rules:
- Include only files that must change.
- Provide the entire corrected file content per patch.
- No backticks, no commentary.

PLAN:
{plan_json}

LATEST REPORT (tail):
{report_tail}

SNIPPETS (existing file contents, truncated):
{snippets}

If tests should be updated, include patches for tests/ files too.
"""

def autofix_loop(plan, proj_dir:Path, requirements, cfg, initial_report):
    report = initial_report
    max_iters = cfg["autofix"]["max_iterations"]
    for i in range(max_iters):
        tail = "\n".join(s.get("stage","?")+": "+(s.get("notes","") or "")[-800:] for s in report.get("stages",[]))
        snippets = collect_snippets(proj_dir, limit_chars=3000)
        resp = chat_once(cfg, [
            {"role":"system","content":"You output only valid JSON with patches, no extra text."},
            {"role":"user","content": PATCH_PROMPT.format(
                plan_json=json.dumps(plan),
                report_tail=tail[-2000:],
                snippets=snippets
            )}
        ])
        try:
            if resp.strip().startswith("```"): resp = resp.strip().split("```",2)[1]
            patches = json.loads(resp).get("patches",[])
            if not patches: break
            for p in patches:
                target = Path(proj_dir / p["path"])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(p["full_text"])
        except Exception:
            break

        # Re-run tests
        from buildrun import build_and_test
        ok, report = build_and_test(plan, proj_dir, cfg)
        if ok:
            return True, report
    return False, report

def collect_snippets(proj_dir:Path, limit_chars=3000):
    texts = []
    for p in list(proj_dir.rglob("*.py")) + list(proj_dir.rglob("*.md")) + list(proj_dir.rglob("*.txt")):
        try:
            t = read_text_safely(p)
            if t:
                texts.append(f"--- {p.relative_to(proj_dir)} ---\n{t[:600]}")
        except Exception:
            pass
    joined = "\n".join(texts)
    return joined[:limit_chars]
