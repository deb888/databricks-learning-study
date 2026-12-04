"""Create a Databricks job with the Jobs API (2.1).

Usage:
    export DATABRICKS_HOST="https://<workspace>.cloud.databricks.com"
    export DATABRICKS_TOKEN="<personal access token>"
    python create_job.py jobs/etl_daily_job.json

Reads a job JSON payload (see jobs/*.json) and POSTs it to /api/2.1/jobs/create.
Prints the new job_id. Requires `requests` (pip install requests).
"""

import json
import os
import sys

import requests


def create_job(host, token, payload_path):
    with open(payload_path) as f:
        payload = json.load(f)
    resp = requests.post(
        f"{host.rstrip('/')}/api/2.1/jobs/create",
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["job_id"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python create_job.py <job-json-path>")
        sys.exit(1)
    host = os.environ["DATABRICKS_HOST"]
    token = os.environ["DATABRICKS_TOKEN"]
    job_id = create_job(host, token, sys.argv[1])
    print("Created job_id:", job_id)
