"""Write an audit record for each important agent step."""
import json
from pathlib import Path
from datetime import datetime, timezone
from .guardrails import mask_personal_information

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AUDIT_FILE = PROJECT_ROOT / "reports" / "task6_agent_audit.jsonl"

def log_step(run_id, step_number, thought, action, action_input,
             observation, status="OK"):
    AUDIT_FILE.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "run_id": run_id,
        "time": datetime.now(timezone.utc).isoformat(),
        "step": step_number,
        "thought": mask_personal_information(thought),
        "action": action,
        "action_input": mask_personal_information(
            json.dumps(action_input, ensure_ascii=False)
        ),
        "observation": mask_personal_information(str(observation)),
        "status": status
    }
    with AUDIT_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

def get_run_audit(run_id):
    if not AUDIT_FILE.exists():
        return []
    matching_records = []
    for line in AUDIT_FILE.read_text(encoding="utf-8").splitlines():
        try:
            record = json.loads(line)
            if record.get("run_id") == run_id:
                matching_records.append(record)
        except json.JSONDecodeError:
            continue
    return matching_records
