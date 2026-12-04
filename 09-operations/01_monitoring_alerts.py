"""List recent runs of a Databricks job and print any failures.

Usage:
    export DATABRICKS_HOST="https://<workspace>.cloud.databricks.com"
    export DATABRICKS_TOKEN="<personal access token>"
    python 01_monitoring_alerts.py <job_id> [limit]

Uses the Jobs API 2.1 (GET /api/2.1/jobs/runs/list). Requires `requests`.
"""

import os
import sys

import requests


def list_runs(host, token, job_id, limit=10):
    resp = requests.get(
        f"{host.rstrip('/')}/api/2.1/jobs/runs/list",
        headers={"Authorization": f"Bearer {token}"},
        params={"job_id": job_id, "limit": limit},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json().get("runs", [])


def main():
    if len(sys.argv) < 2:
        print("Usage: python 01_monitoring_alerts.py <job_id> [limit]")
        sys.exit(1)
    host = os.environ["DATABRICKS_HOST"]
    token = os.environ["DATABRICKS_TOKEN"]
    runs = list_runs(host, token, sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    failures = 0
    for run in runs:
        state = run["state"]["result_state"]
        print(run["run_id"], run["state"]["life_cycle_state"], state,
              run["start_time"])
        if state == "FAILED":
            failures += 1
            print("  FAILED — error:", run["state"].get("state_message", ""))
    print(f"{len(runs)} runs checked, {failures} failed.")
    # In production, post `failures` to your alerting webhook here.


if __name__ == "__main__":
    main()
