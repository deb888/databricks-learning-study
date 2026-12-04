# 08 — Unity Catalog

Unity Catalog is Databricks' governance layer: one place for catalogs,
schemas, tables, volumes, and who can do what with them.

## Concepts

- **Three-level namespace**: `catalog.schema.table`. The old
  `hive_metastore` is a single catalog; Unity Catalog lets you have many
  (e.g. `dev`, `prod`, `shared`).
- **Volumes**: governed file storage inside a schema — where landing/checkpoint
  data lives in this repo (`/Volumes/main/default/landing`).
- **Grants**: `GRANT SELECT ON TABLE ... TO <group>` / `GRANT USE CATALOG ...`.
  Grants are the only access control — no more per-cluster table ACLs.
- **Managed vs external tables**: managed tables live in the catalog's
  storage; external tables point at your own cloud storage path.
- **Lineage**: Unity Catalog tracks column-level lineage automatically —
  open a table in Catalog Explorer → Lineage to see which jobs/notebooks
  wrote it and which dashboards read it.
- **INFORMATION_SCHEMA**: query the catalog itself
  (`SELECT * FROM main.information_schema.tables`).

## Files

| File | What it does |
|------|--------------|
| `01_catalog_setup.sql` | Create catalog/schema/volume, grants, examples |

## How to run

Run `01_catalog_setup.sql` in the SQL editor as a workspace admin (or ask
your admin for the catalog). Replace `<group>` / `<you>` with real names.
Community Edition has no Unity Catalog — read this folder, don't run it.
