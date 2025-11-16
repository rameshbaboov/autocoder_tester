High-level architecture

Goal: You drop a requirements.md (or .txt/.docx extracted to text) into ./inputs/. The system:

plans a project,

scaffolds files,

generates code + tests,

installs deps, builds, and runs tests,

if tests fail, loops with error logs to auto-fix (N iterations),

leaves you with a repo you can run and extend.

Components

Controller (Python, conda): Orchestrates steps and tooling.

LLM Provider Abstraction:

Default: Ollama deepseek-coder (local, free).

Optional: OpenAI model for hard planning/refactor steps (toggle in config).

Planner: Turns requirements → Plan JSON (language, files, deps, commands).

Generator: Produces code for each file and unit tests from plan.

Builder/Runner: Creates env, installs deps, compiles/builds (when applicable), runs tests.

Auto-fix loop: Feeds errors + file snippets back to the LLM to propose patches (bounded iterations).

Reporter: Summarizes results and leaves logs.

Languages

Start with Python (fastest path). The design is plugin-based so you can later add:

Node/TS (npm/jest),

Java (maven/junit),

C/C++ (gcc/ctest).
Quick start (conda + ollama)
# 0) Conda env
conda create -n autodev python=3.11 -y
conda activate autodev

# 1) Python deps
pip install pydantic rich jinja2 requests tomlkit pytest jsonschema

# 2) Ollama
# Install Ollama (if not already), then:
ollama pull deepseek-coder:latest   # or deepseek-coder-v2 if you have it
# Make sure ollama service is running

# 3) Project
mkdir auto-dev && cd auto-dev


Create these files/folders (content provided below):

auto-dev/
  autodev.py
  llm_providers.py
  planning.py
  generation.py
  buildrun.py
  fixer.py
  utils.py
  config.yaml
  inputs/requirements.md
  outputs/ (created at runtime)

How it works (end-to-end)


Plan
DeepSeek reads the requirements and outputs a JSON plan (files, deps, commands).


Generate
For each file, DeepSeek emits the exact file content (including tests).


Build & Test
For Python: creates ./.venv, installs packages, runs pytest -q.


Auto-fix
On failure, it sends the failing logs + file snippets back to DeepSeek for patches.
We re-write files and re-run tests for up to autofix.max_iterations.


Report
Summary written to autodev-report.json and printed.



Why this design works


Local-first & inexpensive: Ollama + DeepSeek does most of the heavy lifting on your machine.


Deterministic file emission: We force “single-file exact contents” responses to avoid chatter.


Tight feedback loop: Build/test logs are the best supervision signal; the fixer loop exploits that.


Extensible: Add builders for Node/Java/C++ by mapping the commands.* to standard toolchains.



Optional upgrades (when you’re ready)


RAG on requirements: Drop PDFs into inputs/, auto-extract text and feed to planner.


Static analysis: Add ruff, mypy, bandit; feed violations into the fixer loop.


Spec enforcement: Validate plan JSON against the schema with jsonschema before generation.


Multi-agent prompts: Use OpenAI model only for planning/refactor, DeepSeek for codegen (flip in config.yaml).


Change requests: Add inputs/changes.md; rerun generation for only impacted files (ask LLM for affected set).


Watch mode: watchdog to re-run when requirements.md changes.



What you do


Supply/curate the requirements.


Review final code & tests; run additional acceptance tests; push to your VCS.


If needed, edit plan.json and rerun the generation step to enforce exact filenames/commands.



If you want, I can drop a ready-to-run zip of these files next, or tailor the default planner to your usual project types (APIs, CLIs, small web apps, data jobs).