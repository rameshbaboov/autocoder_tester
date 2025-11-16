import subprocess, sys, os
from pathlib import Path
from utils import run_cmd

def build_and_test(plan, proj_dir:Path, cfg):
    report = {"success": False, "stages":[]}
    def stage(name, func):
        try:
            func()
            report["stages"].append({"stage":name,"status":"ok","notes":""})
        except subprocess.CalledProcessError as e:
            out = (e.stdout or b"").decode(errors="ignore") + (e.stderr or b"").decode(errors="ignore")
            report["stages"].append({"stage":name,"status":"fail","notes":out[-2000:]})
            raise
        except Exception as e:
            report["stages"].append({"stage":name,"status":"fail","notes":str(e)})
            raise

    try:
        if plan["language"]=="python":
            # lightweight venv inside project (keep conda env clean)
            stage("setup venv", lambda: run_cmd(["python","-m","venv",".venv"], cwd=proj_dir))
            py = proj_dir/".venv/bin/python"
            pip = proj_dir/".venv/bin/pip"
            inst = plan["commands"].get("install","")
            if inst:
                stage("install", lambda: run_cmd([py, "-m", "pip", "install", "--upgrade", "pip"], cwd=proj_dir))
                if Path(proj_dir/"requirements.txt").exists():
                    stage("install reqs", lambda: run_cmd([pip, "install","-r","requirements.txt"], cwd=proj_dir))
            build_cmd = plan["commands"].get("build")
            if build_cmd:
                stage("build", lambda: run_cmd(build_cmd, cwd=proj_dir, shell=True))
            test_cmd = plan["commands"].get("test","")
            if not test_cmd:
                test_cmd = f"{proj_dir}/.venv/bin/python -m pytest -q"
            stage("test", lambda: run_cmd(test_cmd, cwd=proj_dir, shell=True))
        else:
            # Generic path: just run commands if present
            if plan["commands"].get("install"):
                stage("install", lambda: run_cmd(plan["commands"]["install"], cwd=proj_dir, shell=True))
            if plan["commands"].get("build"):
                stage("build",   lambda: run_cmd(plan["commands"]["build"],   cwd=proj_dir, shell=True))
            if plan["commands"].get("test"):
                stage("test",    lambda: run_cmd(plan["commands"]["test"],    cwd=proj_dir, shell=True))

        report["success"] = True
    except Exception:
        report["success"] = False
    return report["success"], report
