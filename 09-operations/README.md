# 09 — Operations

Running pipelines is only half the job. This folder is the other half:
knowing when they break, keeping secrets safe, and not burning money.

## Concepts

- **Monitoring**: list job runs with the Jobs API (`GET /api/2.1/jobs/runs/list`),
  check the latest run state, and alert on failure. The script
  `01_monitoring_alerts.py` shows the pattern.
- **Alerts / webhooks**: `webhook_notifications` on a job posts a JSON payload
  to a URL (Slack, Teams, PagerDuty) on failure/success. Set it in the job
  JSON (see `06-workflows-jobs/jobs/etl_daily_job.json` — add a
  `webhook_notifications` block the same way as `email_notifications`).
- **Cluster policies**: JSON rules that limit what clusters users can create
  (node types, max workers, autotermination). Admins set them; the example in
  `cluster_policy.json` caps a learning cluster to a single node.
- **Secrets**: never put tokens in notebooks. Store them in a secret scope
  (`databricks secrets create-scope ...`) and read with
  `dbutils.secrets.get(scope="...", key="...")`.
- **Cost**: for learning, Single Node clusters, auto-termination 30 min,
  and `availableNow` / scheduled jobs instead of always-on clusters.
  Serverless compute (where available) bills per second of actual work.

## Files

| File | What it does |
|------|--------------|
| `01_monitoring_alerts.py` | List recent job runs, print failures (Jobs API) |
| `cluster_policy.json` | Example cluster policy: single-node learning cluster |
