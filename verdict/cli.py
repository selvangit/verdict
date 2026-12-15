"""Verdict CLI: run checks, emit a signed evidence bundle, fail closed."""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path

def run_check(cmd: str) -> dict:
    start = time.time()
    proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return {
        "name": cmd,
        "status": "pass" if proc.returncode == 0 else "fail",
        "exit_code": proc.returncode,
        "duration_ms": int((time.time() - start) * 1000),
        "stdout_tail": proc.stdout[-500:],
        "stderr_tail": proc.stderr[-500:],
    }

def bundle(task, checks, cost_usd=None, model=None, skill=None):
    decision = "PASS" if checks and all(c["status"] == "pass" for c in checks) else "BLOCK"
    body = {
        "verdict": decision,
        "task": task,
        "checks": checks,
        "cost": {"usd": cost_usd, "model": model,
                 "cost_per_successful_task_usd": cost_usd if decision == "PASS" else None},
        "skill": skill,
        "schema": "verdict/0.1",
    }
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    body["evidence_hash"] = f"sha256:{digest}"
    return body

def cmd_run(args):
    checks = [run_check(c) for c in args.check]
    result = bundle(args.task, checks, args.cost_usd, args.model)
    Path(args.out).write_text(json.dumps(result, indent=2))
    print(f"{result['verdict']} — {args.task} ({len(checks)} checks) -> {args.out}")
    return 0 if result["verdict"] == "PASS" else 1

def cmd_skill_check(args):
    root = Path(args.path)
    contract_file = root / "skill.contract.json"
    checks = []
    if not contract_file.exists():
        checks.append({"name": "skill contract present", "status": "fail",
                       "exit_code": 1, "duration_ms": 0,
                       "stdout_tail": "", "stderr_tail": "skill.contract.json missing — no contract, no run"})
        skill = {"name": root.name, "contract": None}
    else:
        contract = json.loads(contract_file.read_text())
        required = ["name", "inputs", "outputs", "allowed_tools", "side_effects", "cost_budget_usd"]
        missing = [k for k in required if k not in contract]
        checks.append({"name": "skill contract complete",
                       "status": "pass" if not missing else "fail",
                       "exit_code": 0 if not missing else 1, "duration_ms": 0,
                       "stdout_tail": "", "stderr_tail": f"missing: {missing}" if missing else ""})
        for golden in contract.get("golden_tasks", []):
            checks.append(run_check(golden["command"]))
        skill = {"name": contract.get("name", root.name), "contract": contract}
    result = bundle(f"skill check: {skill['name']}", checks, skill=skill)
    Path(args.out).write_text(json.dumps(result, indent=2))
    print(f"{result['verdict']} — skill {skill['name']} ({len(checks)} checks) -> {args.out}")
    return 0 if result["verdict"] == "PASS" else 1

def main(argv=None):
    parser = argparse.ArgumentParser(prog="verdict", description="The proof layer for AI agents.")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="Run checks and emit verdict.json")
    run.add_argument("--task", required=True)
    run.add_argument("--check", action="append", required=True, help="Check command (repeatable)")
    run.add_argument("--cost-usd", type=float, default=None)
    run.add_argument("--model", default=None)
    run.add_argument("--out", default="verdict.json")
    run.set_defaults(fn=cmd_run)
    skill = sub.add_parser("skill", help="Skill verification")
    skill_sub = skill.add_subparsers(dest="skill_command", required=True)
    check = skill_sub.add_parser("check", help="Verify a skill contract + golden tasks")
    check.add_argument("path")
    check.add_argument("--out", default="verdict.json")
    check.set_defaults(fn=cmd_skill_check)
    args = parser.parse_args(argv)
    return args.fn(args)

if __name__ == "__main__":
    sys.exit(main())
