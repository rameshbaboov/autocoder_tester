import json
from llm_providers import chat_once

PLAN_SCHEMA = {
 "type":"object",
 "required":["project_name","language","files","commands"],
 "properties":{
   "project_name":{"type":"string"},
   "language":{"type":"string","enum":["python","node","java","cpp"]},
   "dependencies":{"type":"array","items":{"type":"string"}},
   "dev_dependencies":{"type":"array","items":{"type":"string"}},
   "files":{"type":"array","items":{
       "type":"object","required":["path","brief","purpose"],
       "properties":{"path":{"type":"string"},"brief":{"type":"string"},"purpose":{"type":"string"}}
   }},
   "commands":{"type":"object","properties":{
       "setup":{"type":["string","null"]},
       "install":{"type":["string","null"]},
       "build":{"type":["string","null"]},
       "test":{"type":["string","null"]},
       "run":{"type":["string","null"]}
   }}
 }
}

PLAN_PROMPT = """You are a senior software architect.
Given REQUIREMENTS, produce a compact JSON plan (no backticks) that follows this JSON schema:

{schema}

Rules:
- Prefer "python" initially unless the requirements demand another language.
- Always include at least one test file under tests/ and a top-level README.md.
- commands.install/test must be runnable on a Unix shell from project root.
- Keep filenames and deps minimal.

REQUIREMENTS:
---
{requirements}
---
Return ONLY the JSON object.
"""

def plan_project(requirements:str, cfg):
    msg = PLAN_PROMPT.format(schema=json.dumps(PLAN_SCHEMA), requirements=requirements)
    out = chat_once(cfg, [
        {"role":"system","content":"You output only valid JSON that matches the schema, no commentary."},
        {"role":"user","content": msg}
    ])
    # Attempt to extract JSON
    json_str = out.strip()
    # Basic sanitization if model wraps in ```json
    if json_str.startswith("```"):
        json_str = json_str.strip("`")
        json_str = json_str[4:] if json_str.lower().startswith("json") else json_str
    plan = json.loads(json_str)
    # Minimal defaults
    plan.setdefault("dependencies", [])
    plan.setdefault("dev_dependencies", ["pytest"])
    plan.setdefault("commands", {}).setdefault("install", "pip install -r requirements.txt")
    plan["language"] = plan.get("language","python")
    return plan
