#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["httpx", "python-dotenv", "pendulum"]
# ///
"""Read-only Airflow CLI for Shaadi prod & stage instances.

Session auth (CSRF + form login) — the only auth backend enabled on these
instances; ``/api/v1`` rejects basic auth with 401 and no WWW-Authenticate.

GET only. No POST/PUT/PATCH/DELETE against the API is possible through this
tool; the single POST is the login form itself.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Iterator

import httpx
import pendulum
from dotenv import load_dotenv

IST = "Asia/Kolkata"
CSRF_RE = re.compile(r'name="csrf_token"[^>]*value="([^"]+)"')
PAGE_SIZE = 100

# Endpoints this tool is allowed to touch. Anything else is a bug.
SAFE_METHODS = frozenset({"GET"})


class AirflowError(RuntimeError):
    """Fatal, user-facing error — printed without a traceback."""


# ---------------------------------------------------------------- config


def load_env(env: str) -> tuple[str, str, str]:
    """Resolve (host, username, password) for ``env`` from the .env file.

    Falls back to the AIRFLOW_HOST/USERNAME/PASSWORD triple so a single-env
    setup keeps working without the per-env keys.
    """
    load_dotenv(os.path.expanduser("~/.config/af/.env"))
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
    prefix = env.upper()

    host = os.getenv(f"AIRFLOW_{prefix}_HOST") or os.getenv("AIRFLOW_HOST")
    user = os.getenv(f"AIRFLOW_{prefix}_USERNAME") or os.getenv("AIRFLOW_USERNAME")
    pwd = os.getenv(f"AIRFLOW_{prefix}_PASSWORD") or os.getenv("AIRFLOW_PASSWORD")

    missing = [
        name
        for name, val in (
            (f"AIRFLOW_{prefix}_HOST", host),
            (f"AIRFLOW_{prefix}_USERNAME", user),
            (f"AIRFLOW_{prefix}_PASSWORD", pwd),
        )
        if not val
    ]
    if missing:
        raise AirflowError(
            f"missing credentials for --env {env}: {', '.join(missing)}\n"
            f"set them in ~/.config/af/.env"
        )

    return host.rstrip("/"), user, pwd


# ---------------------------------------------------------------- client


class Airflow:
    """Session-authenticated read-only client."""

    def __init__(self, env: str, timeout: float = 60.0):
        self.host, self._user, self._pwd = load_env(env)
        self.env = env
        self._client = httpx.Client(
            base_url=self.host,
            timeout=timeout,
            follow_redirects=False,
        )
        self._authed = False

    def __enter__(self) -> "Airflow":
        return self

    def __exit__(self, *_exc: object) -> None:
        self._client.close()

    # -- auth

    def login(self) -> None:
        """Fetch the login form, scrape its CSRF token, POST credentials.

        Airflow answers a successful login with a 302 to the home page and a
        rejected one by re-rendering the form as 200 — so status is the signal.
        """
        if self._authed:
            return

        page = self._client.get("/login/")
        if page.status_code != 200:
            raise AirflowError(
                f"login page returned {page.status_code} (expected 200) — "
                f"is {self.host} reachable?"
            )

        match = CSRF_RE.search(page.text)
        if not match:
            raise AirflowError(
                "no csrf_token field in the login page; the login form may have "
                "changed or an SSO redirect is in front of it"
            )

        resp = self._client.post(
            "/login/",
            data={
                "csrf_token": match.group(1),
                "username": self._user,
                "password": self._pwd,
            },
        )

        if resp.status_code == 200:
            raise AirflowError(
                f"login rejected for user {self._user!r} on {self.env} "
                "(form re-rendered) — check the credentials in .env"
            )
        if resp.status_code not in (302, 303):
            raise AirflowError(f"unexpected login status {resp.status_code}")

        self._authed = True

    # -- requests

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """GET an API path, returning parsed JSON — or raw text for log endpoints.

        ``taskInstances/*/logs/*`` answers with text/plain, so decoding is driven
        by the response content type rather than assumed.
        """
        self.login()
        clean = {k: v for k, v in (params or {}).items() if v is not None}
        resp = self._client.get(f"/api/v1/{path.lstrip('/')}", params=clean)

        if resp.status_code == 401:
            raise AirflowError(
                "API returned 401 with a valid session cookie — the session "
                "auth backend may have been disabled on this instance"
            )
        if resp.status_code == 404:
            raise AirflowError(f"not found: {path}")
        if resp.status_code >= 400:
            raise AirflowError(f"HTTP {resp.status_code} on {path}: {resp.text[:300]}")

        if "json" not in resp.headers.get("content-type", ""):
            return resp.text
        return resp.json()

    def paginate(
        self,
        path: str,
        key: str,
        params: dict[str, Any] | None = None,
        limit: int | None = None,
        fetch_all: bool = False,
    ) -> list[dict]:
        """Collect ``key`` from a list endpoint.

        With ``fetch_all`` walks every page using total_entries; otherwise
        returns a single page of ``limit`` (default 100) rows.
        """
        params = dict(params or {})
        page_size = min(limit or PAGE_SIZE, PAGE_SIZE) if not fetch_all else PAGE_SIZE

        params["limit"] = page_size
        params["offset"] = 0
        first = self.get(path, params)
        rows = list(first.get(key, []))

        if not fetch_all:
            return rows[:limit] if limit else rows

        total = first.get("total_entries", len(rows))
        while len(rows) < total:
            params["offset"] = len(rows)
            batch = self.get(path, params).get(key, [])
            if not batch:  # defensive: server disagrees with total_entries
                break
            rows.extend(batch)

        return rows


# ---------------------------------------------------------------- time


def to_utc_iso(value: str | None) -> str | None:
    """Parse a user-supplied date filter, assuming IST when no zone is given."""
    if not value:
        return None
    try:
        parsed = pendulum.parse(value, tz=IST)
    except Exception as exc:  # pendulum raises a variety of parse errors
        raise AirflowError(f"cannot parse date {value!r}: {exc}") from exc
    return parsed.in_tz("UTC").to_iso8601_string()


def fmt_ts(value: str | None, utc: bool = False) -> str:
    if not value:
        return "-"
    try:
        moment = pendulum.parse(value)
    except Exception:
        return str(value)
    if not utc:
        moment = moment.in_tz(IST)
    return moment.format("YYYY-MM-DD HH:mm:ss")


def fmt_dur(seconds: Any) -> str:
    if seconds in (None, ""):
        return "-"
    try:
        total = int(float(seconds))
    except (TypeError, ValueError):
        return str(seconds)
    if total < 60:
        return f"{total}s"
    if total < 3600:
        return f"{total // 60}m{total % 60:02d}s"
    return f"{total // 3600}h{(total % 3600) // 60:02d}m"


# ---------------------------------------------------------------- output


def emit(rows: list[dict], columns: list[tuple[str, str]], table: bool, utc: bool) -> None:
    """Print ``rows`` as JSON, or as a padded table when ``table`` is set.

    ``columns`` is a list of (header, field) pairs; a field suffixed ``:ts``
    is rendered as a timestamp and ``:dur`` as a duration.
    """
    if not table:
        print(json.dumps(rows, indent=2, default=str))
        return

    if not rows:
        print("(no rows)")
        return

    def cell(row: dict, field: str) -> str:
        name, _, kind = field.partition(":")
        val = row.get(name)
        if kind == "ts":
            return fmt_ts(val, utc)
        if kind == "dur":
            return fmt_dur(val)
        if val is None:
            return "-"
        if isinstance(val, bool):
            return "yes" if val else "no"
        if isinstance(val, (list, dict)):
            return json.dumps(val, default=str)
        return str(val)

    headers = [h for h, _ in columns]
    body = [[cell(r, f) for _, f in columns] for r in rows]
    widths = [
        max(len(headers[i]), *(len(r[i]) for r in body)) for i in range(len(headers))
    ]

    line = "  ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
    print(line)
    print("  ".join("-" * w for w in widths))
    for r in body:
        print("  ".join(c.ljust(widths[i]) for i, c in enumerate(r)))

    print(f"\n{len(rows)} row{'s' if len(rows) != 1 else ''}"
          f"{'' if utc else '  (times IST)'}")


def emit_one(obj: dict) -> None:
    print(json.dumps(obj, indent=2, default=str))


# ---------------------------------------------------------------- filters


def date_filters(args: argparse.Namespace, *names: str) -> dict[str, str | None]:
    """Translate --foo-date-gte style args into UTC API query params."""
    out: dict[str, str | None] = {}
    for name in names:
        value = getattr(args, name.replace("-", "_"), None)
        if value:
            out[name.replace("-", "_")] = to_utc_iso(value)
    return out


# ---------------------------------------------------------------- commands


def cmd_system(af: Airflow, args: argparse.Namespace) -> None:
    if args.subcommand == "health":
        data = af.get("health")
        if not args.table:
            emit_one(data)
            return
        rows = [
            {"component": name, "status": (info or {}).get("status", "-"),
             "detail": (info or {}).get("latest_scheduler_heartbeat")
             or (info or {}).get("latest_triggerer_heartbeat") or "-"}
            for name, info in data.items()
        ]
        emit(rows, [("COMPONENT", "component"), ("STATUS", "status"),
                    ("HEARTBEAT", "detail:ts")], True, args.utc)
    else:
        emit_one(af.get("version"))


def cmd_dags(af: Airflow, args: argparse.Namespace) -> None:
    if args.subcommand == "list":
        params: dict[str, Any] = {"only_active": args.only_active or None}
        if args.paused is not None:
            params["paused"] = str(args.paused).lower()
        if args.tag:
            params["tags"] = [t.strip() for t in args.tag.split(",") if t.strip()]
        if args.dag_id_pattern:
            params["dag_id_pattern"] = args.dag_id_pattern

        rows = af.paginate("dags", "dags", params, args.limit, args.all)
        emit(rows, [("DAG_ID", "dag_id"), ("PAUSED", "is_paused"),
                    ("ACTIVE", "is_active"), ("SCHEDULE", "schedule_interval"),
                    ("OWNERS", "owners"), ("TAGS", "tags")], args.table, args.utc)

    elif args.subcommand == "show":
        emit_one(af.get(f"dags/{args.dag_id}"))

    elif args.subcommand == "details":
        emit_one(af.get(f"dags/{args.dag_id}/details"))

    elif args.subcommand == "tasks":
        rows = af.paginate(f"dags/{args.dag_id}/tasks", "tasks", None, args.limit, False)
        emit(rows, [("TASK_ID", "task_id"), ("OPERATOR", "operator_name"),
                    ("TRIGGER_RULE", "trigger_rule"), ("RETRIES", "retries"),
                    ("POOL", "pool")], args.table, args.utc)

    elif args.subcommand == "task-detail":
        emit_one(af.get(f"dags/{args.dag_id}/tasks/{args.task_id}"))


def cmd_runs(af: Airflow, args: argparse.Namespace) -> None:
    if args.subcommand == "list":
        params: dict[str, Any] = {"order_by": "-start_date"}
        if args.state:
            params["state"] = [args.state]
        params.update(date_filters(
            args, "start-date-gte", "start-date-lte", "end-date-gte",
            "end-date-lte", "execution-date-gte", "execution-date-lte",
            "updated-at-gte", "updated-at-lte",
        ))

        rows = af.paginate(
            f"dags/{args.dag_id}/dagRuns", "dag_runs", params, args.limit, args.all
        )
        emit(rows, [("RUN_ID", "dag_run_id"), ("STATE", "state"),
                    ("START", "start_date:ts"), ("END", "end_date:ts"),
                    ("TYPE", "run_type")], args.table, args.utc)
    else:
        emit_one(af.get(f"dags/{args.dag_id}/dagRuns/{args.run_id}"))


def cmd_tasks(af: Airflow, args: argparse.Namespace) -> None:
    base = f"dags/{args.dag_id}/dagRuns/{args.run_id}/taskInstances"

    if args.subcommand == "list":
        params: dict[str, Any] = {}
        if args.state:
            params["state"] = [args.state]
        if args.duration_min is not None:
            params["duration_gte"] = args.duration_min
        if args.duration_max is not None:
            params["duration_lte"] = args.duration_max
        params.update(date_filters(
            args, "start-date-gte", "start-date-lte", "end-date-gte", "end-date-lte",
        ))

        rows = af.paginate(base, "task_instances", params, args.limit, args.all)
        for row in rows:  # surface retry state as current/max
            row["tries"] = f"{row.get('try_number', 0)}/{row.get('max_tries', 0)}"
        emit(rows, [("TASK_ID", "task_id"), ("STATE", "state"), ("TRY", "tries"),
                    ("START", "start_date:ts"), ("END", "end_date:ts"),
                    ("DURATION", "duration:dur")], args.table, args.utc)

    elif args.subcommand == "show":
        emit_one(af.get(f"{base}/{args.task_id}"))

    elif args.subcommand == "dependencies":
        emit_one(af.get(f"{base}/{args.task_id}/dependencies"))

    elif args.subcommand == "links":
        emit_one(af.get(f"{base}/{args.task_id}/links"))

    elif args.subcommand == "log":
        cmd_log(af, args, base)


def cmd_log(af: Airflow, args: argparse.Namespace, base: str) -> None:
    """Fetch task logs, resolving which attempt(s) to pull."""
    instance = af.get(f"{base}/{args.task_id}")
    latest = instance.get("try_number") or 1

    if args.try_number:
        tries: list[int] = [args.try_number]
    elif args.all_tries:
        tries = list(range(1, latest + 1))
    else:
        tries = [latest]
        if latest > 1:
            print(f"# {latest} attempts exist; showing try {latest}. "
                  f"use --all-tries for all\n", file=sys.stderr)

    for attempt in tries:
        if len(tries) > 1:
            print(f"\n{'=' * 70}\n=== try {attempt}/{latest}\n{'=' * 70}")
        try:
            data = af.get(
                f"{base}/{args.task_id}/logs/{attempt}",
                {"full_content": "true" if args.full else None},
            )
        except AirflowError as exc:
            print(f"(try {attempt}: {exc})", file=sys.stderr)
            continue

        content = data.get("content", "") if isinstance(data, dict) else str(data)
        if args.tail:
            lines = content.splitlines()
            content = "\n".join(lines[-args.tail:])
        print(content)


def cmd_pools(af: Airflow, args: argparse.Namespace) -> None:
    if args.subcommand == "list":
        rows = af.paginate("pools", "pools", None, args.limit, False)
        emit(rows, [("NAME", "name"), ("SLOTS", "slots"),
                    ("RUNNING", "occupied_slots"), ("QUEUED", "queued_slots"),
                    ("OPEN", "open_slots")], args.table, args.utc)
    else:
        emit_one(af.get(f"pools/{args.name}"))


def cmd_errors(af: Airflow, args: argparse.Namespace) -> None:
    if args.subcommand == "list":
        rows = af.paginate("importErrors", "import_errors", None, args.limit, False)
        for row in rows:  # full stack traces make the table unreadable
            trace = (row.get("stack_trace") or "").strip().splitlines()
            row["summary"] = trace[-1][:110] if trace else "-"
        emit(rows, [("ID", "import_error_id"), ("FILE", "filename"),
                    ("WHEN", "timestamp:ts"), ("ERROR", "summary")],
             args.table, args.utc)
    else:
        emit_one(af.get(f"importErrors/{args.id}"))


# ---------------------------------------------------------------- parser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="airflow.py",
        description="Read-only Airflow CLI for Shaadi prod & stage (session auth).",
    )
    subs = parser.add_subparsers(dest="command", required=True)

    def common(p: argparse.ArgumentParser) -> None:
        p.add_argument("-e", "--env", required=True, choices=["prod", "stage"])
        p.add_argument("-t", "--table", action="store_true", help="human-readable table")
        p.add_argument("--utc", action="store_true", help="raw UTC instead of IST")

    def paging(p: argparse.ArgumentParser) -> None:
        p.add_argument("--limit", type=int, help="rows to fetch (max 100/page)")
        p.add_argument("--all", action="store_true", help="fetch every page")

    def dates(p: argparse.ArgumentParser, *names: str) -> None:
        for name in names:
            p.add_argument(f"--{name}", metavar="ISO8601",
                           help=f"{name} filter (IST assumed if no timezone)")

    # system
    system = subs.add_parser("system").add_subparsers(dest="subcommand", required=True)
    for name in ("health", "version"):
        common(system.add_parser(name))

    # dags
    dags = subs.add_parser("dags").add_subparsers(dest="subcommand", required=True)
    p = dags.add_parser("list")
    common(p), paging(p)
    p.add_argument("--paused", type=lambda v: v.lower() == "true",
                   choices=[True, False], metavar="true|false")
    p.add_argument("--tag", help="comma-separated tags")
    p.add_argument("--dag-id-pattern")
    p.add_argument("--only-active", action="store_true")

    for name in ("show", "details"):
        p = dags.add_parser(name)
        common(p)
        p.add_argument("--dag-id", required=True)

    p = dags.add_parser("tasks")
    common(p), paging(p)
    p.add_argument("--dag-id", required=True)

    p = dags.add_parser("task-detail")
    common(p)
    p.add_argument("--dag-id", required=True)
    p.add_argument("--task-id", required=True)

    # runs
    runs = subs.add_parser("runs").add_subparsers(dest="subcommand", required=True)
    p = runs.add_parser("list")
    common(p), paging(p)
    p.add_argument("--dag-id", required=True)
    p.add_argument("--state", choices=["failed", "success", "running", "queued"])
    dates(p, "start-date-gte", "start-date-lte", "end-date-gte", "end-date-lte",
          "execution-date-gte", "execution-date-lte", "updated-at-gte",
          "updated-at-lte")

    p = runs.add_parser("show")
    common(p)
    p.add_argument("--dag-id", required=True)
    p.add_argument("--run-id", required=True)

    # tasks
    tasks = subs.add_parser("tasks").add_subparsers(dest="subcommand", required=True)
    p = tasks.add_parser("list")
    common(p), paging(p)
    p.add_argument("--dag-id", required=True)
    p.add_argument("--run-id", required=True)
    p.add_argument("--state")
    p.add_argument("--duration-min", type=float, metavar="SECONDS")
    p.add_argument("--duration-max", type=float, metavar="SECONDS")
    dates(p, "start-date-gte", "start-date-lte", "end-date-gte", "end-date-lte")

    for name in ("show", "dependencies", "links"):
        p = tasks.add_parser(name)
        common(p)
        p.add_argument("--dag-id", required=True)
        p.add_argument("--run-id", required=True)
        p.add_argument("--task-id", required=True)

    p = tasks.add_parser("log")
    common(p)
    p.add_argument("--dag-id", required=True)
    p.add_argument("--run-id", required=True)
    p.add_argument("--task-id", required=True)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--all-tries", action="store_true", help="every attempt")
    group.add_argument("--try-number", type=int, help="one specific attempt")
    p.add_argument("--tail", nargs="?", const=50, type=int, metavar="N",
                   help="last N lines (default 50)")
    p.add_argument("--full", action="store_true", help="untruncated content")

    # pools
    pools = subs.add_parser("pools").add_subparsers(dest="subcommand", required=True)
    p = pools.add_parser("list")
    common(p), paging(p)
    p = pools.add_parser("show")
    common(p)
    p.add_argument("--name", required=True)

    # errors
    errors = subs.add_parser("errors").add_subparsers(dest="subcommand", required=True)
    p = errors.add_parser("list")
    common(p), paging(p)
    p = errors.add_parser("show")
    common(p)
    p.add_argument("--id", required=True)

    return parser


DISPATCH = {
    "system": cmd_system,
    "dags": cmd_dags,
    "runs": cmd_runs,
    "tasks": cmd_tasks,
    "pools": cmd_pools,
    "errors": cmd_errors,
}


def main() -> int:
    args = build_parser().parse_args()
    try:
        with Airflow(args.env) as af:
            DISPATCH[args.command](af, args)
    except AirflowError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except httpx.HTTPError as exc:
        print(f"error: connection failed: {exc}", file=sys.stderr)
        return 1
    except BrokenPipeError:  # piping into head
        return 0
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
