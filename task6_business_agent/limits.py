from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

MAX_ITERATIONS = 15
MAX_TOKENS = 4000
MAX_RUNS_PER_HOUR = 5

_recent_runs = defaultdict(deque)

def register_run(user_id):
    now = datetime.now(timezone.utc)
    runs = _recent_runs[user_id]
    while runs and now - runs[0] > timedelta(hours=1):
        runs.popleft()
    if len(runs) >= MAX_RUNS_PER_HOUR:
        raise RuntimeError("Run limit reached. Please try again later.")
    runs.append(now)

def check_agent_limits(step_count, estimated_tokens):
    if step_count >= MAX_ITERATIONS:
        raise RuntimeError("Maximum agent steps reached.")
    if estimated_tokens > MAX_TOKENS:
        raise RuntimeError("Agent token budget reached.")
