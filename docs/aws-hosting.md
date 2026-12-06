# Hosting Databricks on AWS

A plain-English guide to what "hosting Databricks on AWS" actually means,
how to set up a workspace, and how it works once it is running.

> You do **not** install Databricks on an EC2 instance like a normal app.
> Databricks is a managed service. Databricks runs the management side,
> and your AWS account runs the compute and the storage.

## 1. The big idea: control plane vs data plane

Databricks on AWS is split into two parts.

### Control plane — Databricks' AWS account

This is everything Databricks runs **for** you:

- the workspace web UI (notebooks, dashboards, the REST API)
- the job scheduler (Workflows)
- the cluster manager (it decides which clusters to start)
- the notebook server
- the Unity Catalog metastore (tables, schemas, permissions, lineage)
- MLflow tracking

It stores notebook code, job definitions, cluster settings and access
lists, encrypted at rest. It never sees your actual data.

### Data plane — your AWS account

This is everything that runs in **your** AWS account, inside your VPC:

- EC2 instances — the Spark driver and worker nodes
- EBS volumes attached to those instances
- S3 buckets — your Delta tables and the workspace root storage
- the network traffic between the cluster nodes

All of your data stays in your account. The control plane only sends
instructions ("start a cluster", "run this notebook cell") and gets back
results (cell output, metrics, status). Think of it like a cockpit and
an engine room: Databricks owns the cockpit, you own the engine room
and the cargo.

When you delete a workspace, only the control-plane workspace goes away.
Your Delta tables in your own S3 buckets stay there until you delete
them yourself.

## 2. How a notebook run works, step by step

Say you open a notebook and run a cell that reads a CSV from S3,
cleans it, and writes a Delta table.

1. **You write code.** Your browser sends the cell to the control plane.
2. **The control plane plans the run.** It checks your permissions
   (Unity Catalog) and the cluster you attached.
3. **The control plane launches a cluster.** Using the AWS APIs, it
   creates EC2 instances in your VPC — one driver node and one or more
   worker nodes. See `01-foundations/01_workspace_basics.py` for what
   a cluster is.
4. **Your code goes to the driver.** The cluster manager sends the
   notebook cell to the Spark driver running on the driver node.
5. **Spark splits the work.** The driver divides the job into tasks
   and sends them to the workers. The workers read the CSV from S3,
   transform it in parallel, and write the Delta table back to S3.
   Delta Lake adds the transaction log that makes the table reliable —
   see `03-delta-lake/`.
6. **Only results come back.** The driver sends cell output, row counts
   and metrics to the control plane, which shows them in your browser.
   The data itself never leaves your AWS account.

If the cluster is idle for a while, auto-termination shuts it down so
you stop paying for the EC2 instances. Start it again and the same
flow repeats.

## 3. Step-by-step workspace setup

### Step 0 — Before you start

- An AWS account you can administer (or an AWS admin who will help).
- A region. Pick the one closest to your users and data — for most
  Australian teams that is `ap-southeast-2` (Sydney).
- A Databricks account. You can create one from
  [databricks.com](https://www.databricks.com) or subscribe through
  the AWS Marketplace, which puts the Databricks bill on your AWS bill.

### Step 1 — Subscribe

- **AWS Marketplace:** search for Databricks, subscribe, and you are
  taken to the Databricks account console to create workspaces.
- **Direct:** sign up on databricks.com and link your AWS account
  during workspace creation.

Either way, you end up with a Databricks account that can create
workspaces in your AWS account.

### Step 2 — Create the cross-account IAM role

Databricks needs permission to launch EC2, create security groups and
read S3 in your account — but only for your workspaces. You create an
IAM role in your AWS account with a trust policy that allows
Databricks to assume it, and attach the managed policy Databricks
provides for workspace setup. Databricks never asks for your AWS root
credentials, and you can revoke the role at any time.

In the Databricks account console, you register this role as a
**credential configuration**, so the workspace knows which role to use.

### Step 3 — Choose your VPC

You have two choices:

| Option | What happens | Best for |
|---|---|---|
| **Databricks-managed VPC** (default) | Databricks creates a VPC in your account, with public and private subnets, a NAT gateway and the right security groups | Learning, trials, first workspace |
| **Customer-managed VPC** | You bring your own VPC, subnets and security groups, and tell Databricks to use them | Production, companies with strict networking rules, existing VPCs |

For a customer-managed VPC you need at least **two private subnets**
in different Availability Zones, a NAT gateway (or VPC endpoints) so
cluster nodes can reach the control plane, and security groups that
allow all traffic between cluster nodes. Databricks publishes the
exact subnet, DNS and security-group requirements in its AWS docs —
check them before you start, because a wrong subnet is the most
common setup failure.

You register the VPC choice as a **network configuration** in the
account console.

### Step 4 — Choose your storage: the S3 root bucket

Every workspace needs an S3 bucket as its **root storage** (also called
DBFS root). Databricks stores workspace system files there. Your own
Delta tables should live in separate buckets you control — see
`03-delta-lake/` and `08-unity-catalog/` for how tables are organised
in Unity Catalog.

Register the bucket as a **storage configuration** in the account
console. The bucket must be in the same region as the workspace.

### Step 5 — Create the workspace

In the account console: pick a name, region, credential configuration
(Step 2), network configuration (Step 3) and storage configuration
(Step 4), then create it. Databricks provisions the control-plane
workspace and wires it to your AWS account. This usually takes a few
minutes.

### Step 6 — Set up Unity Catalog

Create a Unity Catalog metastore (one per region, usually shared across
workspaces), attach it to the workspace, and create a catalog, schemas
and volumes for your data. Unity Catalog is where permissions, lineage
and auditing live — do not skip it in production. Work through
`08-unity-catalog/01_catalog_setup.sql`.

### Step 7 — Create a cluster and run something

- Create a small cluster (single node is fine for learning) and
  attach a notebook from `01-foundations/`.
- Run `01-foundations/02_spark_sql_basics.sql` to check the setup.
- When you are ready for scheduled work, see `06-workflows-jobs/`
  for Jobs, and `10-production/` for Asset Bundles and CI/CD.

## 4. Networking: Secure Cluster Connectivity and PrivateLink

### Secure Cluster Connectivity (SCC) — the default you want

With SCC, cluster nodes have **no public IP addresses**. They only
make outbound connections to the control plane through a NAT gateway.
Nobody on the internet can reach your clusters directly. Turn SCC on
for every workspace unless you have a specific reason not to.

### AWS PrivateLink — no public internet at all

PrivateLink replaces the NAT-gateway path with VPC endpoints, so
traffic between your VPC and the control plane stays on the AWS
backbone:

- **Front-end PrivateLink:** you reach the Databricks UI and API
  through a VPC endpoint in your VPC.
- **Back-end PrivateLink:** clusters talk to the control plane through
  a VPC endpoint.

PrivateLink costs more and takes more setup (endpoint services, DNS,
security groups), so use it for production or regulated data, not for
a first learning workspace.

## 5. Serverless compute vs classic clusters

### Classic clusters

You choose the instance type, number of workers and Spark version.
Databricks launches EC2 instances in your VPC. You pay for the EC2
while the cluster runs, even if it is idle. You control everything —
good for long-running streaming jobs (see `07-streaming/`) and jobs
that need a specific instance type or library.

### Serverless compute

Databricks hosts the compute for you. For SQL warehouses, serverless
notebooks and some jobs, there are no EC2 instances in your account
to manage — Databricks starts and stops the compute, and you pay per
use. It is simpler and often cheaper for short, bursty work, but you
give up some control (no custom instance types, no VPC networking of
your own). For learning and most SQL work, start serverless. For
production ETL and streaming, classic clusters are still common.

## 6. What it costs

You pay two bills:

1. **Databricks — Databricks Units (DBUs).** A DBU is Databricks'
   unit of compute. The price per DBU depends on the workload type
   (Jobs compute is cheaper than all-purpose interactive compute)
   and on your pricing tier (Standard vs Premium).
2. **AWS — the infrastructure in your account.** EC2 instances,
   EBS volumes, S3 storage and requests, NAT gateway data, and any
   PrivateLink endpoints. This is a normal AWS bill, in your account.

Cost tips that matter in practice:

- Use **Jobs compute** for scheduled work instead of all-purpose
  clusters — it is cheaper and it shuts down when the job finishes.
  See `06-workflows-jobs/`.
- Turn on **autoscaling** and **auto-termination** (15–30 minutes for
  learning, shorter for production jobs). See `09-operations/`.
- Use **single-node clusters** for learning and small data.
- Use **cluster policies** (`09-operations/cluster_policy.json`) to
  stop anyone launching a huge cluster by accident.
- Put a **budget alarm** on the AWS account and on the Databricks
  workspace, and check the Databricks cost dashboards weekly.

## 7. Security checklist

- [ ] Unity Catalog on, with a metastore per region — no legacy
      Hive metastore or open table ACLs in production.
- [ ] SCC on; no public IPs on cluster nodes.
- [ ] PrivateLink for production / sensitive data.
- [ ] Least-privilege IAM: the cross-account role can only do what
      Databricks needs, and cluster instance roles can only reach
      the S3 buckets they need.
- [ ] Secrets in a secret scope or AWS Secrets Manager — never in
      notebook code. See `09-operations/`.
- [ ] Audit logs on, sent to your S3 bucket or SIEM.
- [ ] Customer-managed keys (CMK) for encryption if your organisation
      requires it.
- [ ] SCIM / SSO for user login, with groups mapped to Unity Catalog
      grants — no shared logins.
- [ ] Cluster policies to limit instance types, Spark versions and
      auto-termination.

## 8. Learning vs production

| | Learning | Production |
|---|---|---|
| Workspace | **Community Edition** — free, hosted by Databricks, no AWS account needed. Enough for folders `01`–`05` and `07` | Paid workspace in your AWS account, Premium tier for Unity Catalog, PrivateLink and audit logs |
| Clusters | Single-node or serverless | Autoscaling classic clusters, or serverless SQL warehouses |
| Jobs | Not available on Community Edition | Workflows with retries, alerts and continuous (perpetual) jobs — `06-workflows-jobs/` |
| Data | Sample data in `data/`, DBFS `/FileStore/` | Unity Catalog volumes and Delta tables in your own S3 buckets |
| Deploy | Upload notebooks by hand | Asset Bundles + GitHub Actions CI/CD — `10-production/` |

If you only want to learn, start with Community Edition and this
repo — you do not need an AWS account at all. Set up a real AWS
workspace only when you need Jobs, a team workspace, or your own data
in S3.

## 9. Troubleshooting

**"Workspace creation failed — IAM role not trusted."**
The trust policy on the cross-account role is wrong, or the external
ID does not match. Re-check the role Databricks generated for you and
re-create it exactly as shown in the account console.

**"Clusters start, then fail with a network / DNS error."**
Usually a VPC problem: the subnets have no route to a NAT gateway,
DNS hostnames are off, or the security group blocks traffic between
nodes. Check the subnet route tables and that the subnets are in
different Availability Zones.

**"Notebook runs, but S3 reads fail with Access Denied."**
The cluster's instance profile (IAM role) does not have permission
on that bucket, or Unity Catalog has no storage credential for the
external location. Check the instance profile first, then the Unity
Catalog storage credential and grants.

**"Jobs work, but costs are much higher than expected."**
Check for clusters that never terminated, all-purpose clusters used
for scheduled jobs, and oversized instance types. Turn on
auto-termination, switch scheduled work to Jobs compute, and look at
the per-cluster cost in the Databricks admin console.

**"I deleted the workspace but my data is still in S3."**
That is expected — your Delta tables live in your own buckets, not
in the workspace. Delete the buckets (or the tables) yourself when
you are sure you no longer need them, and check for leftover
CloudFormation / IAM roles from the setup.

## Further reading in this repo

- `01-foundations/` — workspaces, clusters, notebooks, Spark SQL
- `03-delta-lake/` — Delta tables, the storage format your data
  lives in on S3
- `04-etl-medallion/` and `05-dlt/` — the pipelines that run on
  those clusters
- `06-workflows-jobs/` — scheduled and continuous jobs
- `08-unity-catalog/` — governance, catalogs and grants
- `09-operations/` — monitoring, alerts, cluster policies, cost
- `10-production/` — Asset Bundles, CI/CD, per-environment config
- `concepts/01-databricks-ki-workspace-cluster.md` — the simple
  version of Section 1, with an everyday analogy
