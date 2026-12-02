---
name: airflow
description: |
  Read-only Airflow CLI for Shaadi prod & stage instances.
  List DAGs, inspect runs with ordering, fetch task logs across retries,
  check pools, view import errors. Paginates all list endpoints.
  Session auth (CSRF + login). No mutations allowed.
triggers:
  - airflow
  - /mananas:airflow
  - airflowprod
  - airflowstage
  - airflow prod
  - airflow stage
  - airflow sandbox
  - airflow dag
  - airflow run
  - airflow task
  - airflow log
  - airflow pool
  - airflow error
  - check airflow
  - fetch airflow log
  - fetch task log
  - list dags
  - dag runs
  - task log
  - airflow status
  - failed dag runs
  - import errors
  - reattempt
  - retry
  - all tries
invocable: true
argument-hint: "[command] [args...]"
---

# /mananas:airflow — Shaadi Airflow CLI

Script:  `${CLAUDE_PLUGIN_ROOT}/skills/airflow/airflow.py`
Env:     `~/.config/af/.env`
Dep:     `httpx`, `python-dotenv`, `pendulum` (auto-installed via uv inline metadata)

Read-only. Session auth. Paginates all list endpoints. Logs auto-detect retry attempts.

## Environments

| Shorthand | Flag | Host | User |
|-----------|------|------|------|
| `airflowprod`, "prod" | `-e prod` | your prod Airflow URL (`AIRFLOW_PROD_HOST`) | your prod user |
| `airflowstage`, "stage", "sandbox" | `-e stage` | your stage Airflow URL (`AIRFLOW_STAGE_HOST`) | your stage user |

"stage" and "sandbox" mean the same instance.

Credentials in `.env` (chmod 600) as `AIRFLOW_{PROD,STAGE}_{HOST,USERNAME,PASSWORD}`.

Never guess the env. If a request doesn't say which, ask — prod and stage differ (stage is all-paused with 4 standing import errors; prod is live).

## Auth

`/api/v1/*` **401s on basic auth** with no `WWW-Authenticate` header — that backend isn't enabled, so 2.10.5 falls back to its default `airflow.api.auth.backend.session`. Login flow: `GET /login/` → scrape `csrf_token` → `POST /login/` → **302** → reuse cookie. A **200** on the POST means credentials were rejected (form re-rendered).

The MCP server `airflow` in `~/.claude.json` uses basic auth, so it handshakes but every call 401s — inert. Prefer this CLI; the MCP server also carries write ops against prod.

Plain HTTP only on both hosts (`https://` fails, `tls.enabled: false` in the ingress) — every login sends the password in cleartext.

## Setup

```bash
# test connectivity (auto-installs deps from inline metadata)
uv run ${CLAUDE_PLUGIN_ROOT}/skills/airflow/airflow.py system health --env prod
```

Credentials auto-loaded from `.env`.

### Convenience Alias

All examples below use `af` as shorthand. Set once per shell:

```bash
alias af="uv run ${CLAUDE_PLUGIN_ROOT}/skills/airflow/airflow.py"
af system health --env prod
```

Or skip alias and use the full command directly:
```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/airflow/airflow.py system health --env prod
```

## Timezone

- **Table output**: timestamps shown in **IST** by default. Add `--utc` for raw UTC.
- **Date filters** (`--start-date-gte`, etc.): treat input as IST if no timezone given.
  Explicit timezones respected (`Z` = UTC, `+05:30` = IST offset).

| Input | Interpreted as | Sent to API as |
|-------|---------------|----------------|
| `2026-03-25 06:30:00` | IST | `2026-03-25T01:00:00Z` |
| `2026-03-25T06:30:00Z` | UTC | `2026-03-25T06:30:00Z` |
| `2026-03-25T06:30:00+05:30` | IST | `2026-03-25T01:00:00Z` |

## CLI Reference

All commands require `--env prod|stage` (`-e`). Use `--table` / `-t` for human-readable output.

### System

```bash
af system health --env prod          # metadatabase, scheduler, triggerer status
af system version --env stage        # Airflow version + git commit
```

### DAGs

```bash
af dags list --env stage [--limit N] [--all] [--paused true|false] [--tag TAG] [--dag-id-pattern PATTERN] [--only-active] [--table]
af dags show --dag-id <id> --env prod
af dags details --dag-id <id> --env stage     # timezone, catchup, concurrency
af dags tasks --dag-id <id> --env prod [--limit N] [--table]
af dags task-detail --dag-id <id> --task-id <id> --env stage
```

`--all` fetches all pages. `--tag` supports comma-separated tags.

### DAG Runs (latest first)

```bash
af runs list --dag-id <id> --env prod [--state failed|success|running|queued] [--limit N] [--all] [--table]
af runs list --dag-id <id> --env stage --state failed --table
af runs list --dag-id <id> --env prod --start-date-gte "2025-06-01 00:00:00" --table
af runs show --dag-id <id> --run-id <id> --env prod
```

Sorted descending by `start_date` (latest first). Date filters (ISO8601, IST assumed):
`--start-date-gte` `--start-date-lte` `--end-date-gte` `--end-date-lte`
`--execution-date-gte` `--execution-date-lte` `--updated-at-gte` `--updated-at-lte`

`--all` fetches all pages.

### Task Instances (with retry info)

```bash
af tasks list --dag-id <id> --run-id <id> --env stage [--state STATE] [--limit N] [--all] [--table]
af tasks list --dag-id <id> --run-id <id> --env prod --state failed --start-date-gte "2025-06-01 00:00:00" --table
af tasks show --dag-id <id> --run-id <id> --task-id <id> --env prod
af tasks dependencies --dag-id <id> --run-id <id> --task-id <id> --env stage
af tasks links --dag-id <id> --run-id <id> --task-id <id> --env prod
```

Table shows `try` column as `current_try/max_tries`. Filters:
`--duration-min N` `--duration-max N` (seconds)
`--start-date-gte` `--start-date-lte` `--end-date-gte` `--end-date-lte` (ISO8601)

`--all` fetches all pages.

### Task Logs (smart retry handling)

```bash
af tasks log --dag-id <id> --run-id <id> --task-id <id> --env prod
af tasks log --dag-id <id> --run-id <id> --task-id <id> --env stage --all-tries
af tasks log --dag-id <id> --run-id <id> --task-id <id> --env prod --try-number 1
af tasks log --dag-id <id> --run-id <id> --task-id <id> --env stage --tail --full
```

Behavior:
- **No flags**: fetches latest attempt's log. If multiple tries exist, prints hint.
- `--all-tries`: fetches ALL try logs, separated by headers. Handles missing tries gracefully.
- `--try-number N`: fetch specific attempt.
- `--tail`: only log tail. `--full`: full content (not truncated).

### Pools

```bash
af pools list --env prod [--limit N] [--table]
af pools show --name <pool-name> --env stage
```

### Import Errors

```bash
af errors list --env prod [--limit N] [--table]
af errors show --id <id> --env stage
```

## Common Workflows

### Find latest failed runs

```bash
af runs list --dag-id my_dag --state failed --env prod --limit 5 --table
```

### Find runs in a date range

```bash
# All runs since June 2025 (IST assumed)
af runs list --dag-id my_dag --env prod --start-date-gte "2025-06-01 00:00:00" --table

# Runs that ended within a specific week
af runs list --dag-id my_dag --env stage --end-date-gte "2025-06-01 00:00:00" --end-date-lte "2025-06-07 23:59:59" --table

# Runs updated recently
af runs list --dag-id my_dag --env prod --updated-at-gte "2025-12-01 00:00:00" --table
```

### Find tasks in a time window

```bash
# Tasks that started after a certain IST time
af tasks list --dag-id my_dag --run-id scheduled__2025-06-01T00:00:00+00:00 --env prod --start-date-gte "2025-06-01 07:30:00" --table

# Tasks that finished before a deadline
af tasks list --dag-id my_dag --run-id scheduled__2025-06-01T00:00:00+00:00 --env prod --end-date-lte "2025-06-01 11:30:00" --table
```

### Fetch logs for a failed task (with retries)

```bash
# 1. find latest failed run
af runs list --dag-id populatesangamengagementdailyagg_reporting_dag --state failed --env prod --limit 1 --table

# 2. list failed tasks (see try count)
af tasks list --dag-id populatesangamengagementdailyagg_reporting_dag --run-id scheduled__2026-07-08T22:06:00+00:00 --env prod --state failed --table

# 3. get latest try log
af tasks log --dag-id populatesangamengagementdailyagg_reporting_dag --run-id scheduled__2026-07-08T22:06:00+00:00 --task-id my_task --env prod

# 4. if retried, see all attempts
af tasks log --dag-id populatesangamengagementdailyagg_reporting_dag --run-id scheduled__2026-07-08T22:06:00+00:00 --task-id my_task --env prod --all-tries
```

### Fetch all DAGs

```bash
af dags list --env prod --all --table | head -30
```

### Fetch all failed runs (auto-paginate)

```bash
af runs list --dag-id my_dag --state failed --env prod --all --table
```

### Compare DAG count between prod and stage

```bash
af dags list --env prod --limit 1
af dags list --env stage --limit 1
```

### Check pool utilization

```bash
af pools list --env prod --table
af pools show --name redshift_pool --env prod
```

### View task timing with retry info

```bash
af tasks list --dag-id my_dag --run-id scheduled__2026-07-08T22:06:00+00:00 --env prod --table
```

### Tasks with long duration

```bash
af tasks list --dag-id my_dag --run-id <run_id> --env prod --duration-min 300 --table
```

### Check import errors

```bash
af errors list --env prod --table
af errors show --id 2017 --env prod
```

## Notes

- **Read-only**: `GET` only against the API. The single POST is the login form itself. No trigger/pause/clear/delete is reachable through this tool.
- **Logs return `text/plain`**, not JSON — decoding is content-type driven. Anything calling `.json()` unconditionally on `/api/v1` breaks on the log endpoints.
- **Timezone**: table timestamps in IST by default. `--utc` for raw UTC.
- **Date filters**: no-timezone input assumed IST, converted to UTC for API.
- **Runs sorted**: latest first (`order_by=-start_date`).
- **Retries**: table shows `try_number/max_tries`. `--all-tries` fetches all attempt logs.
- **Pagination**: `--all` auto-paginates all list endpoints. Use `--limit N` to cap per page.
- **Session**: each command re-authenticates. Session expires after inactivity.
- **Tags**: comma-separated values (e.g. `--tag analytics,shaadi`).
