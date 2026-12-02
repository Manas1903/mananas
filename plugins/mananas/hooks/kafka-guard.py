#!/usr/bin/env python3
"""Kafka watcher guard (dual-schema: Claude Code + Antigravity).

pre  (PreToolUse): deny unbounded or unnamed Kafka consumers in docker;
                   record background watchers; drop them on docker rm/kill/stop.
stop (Stop):       if this session left watchers running, block/continue once and list them.

Why: 2026-11-19 an orphaned `timeout docker run ... kafka-console-consumer` filled
the Nova host disk and took Nova down.
"""
import json, os, re, shlex, subprocess, sys, time

STATE = os.path.expanduser("~/.agents/state/kafka-watchers.tsv")
CONSUMER = re.compile(r"kafka-console-consumer|\bkcat\b|kafkacat|apache/kafka|edenhill/kcat")
SSH_ARG_OPTS = set("bcDEeFIiJLlmOopQRSWw")


def load():
    try:
        return [l.rstrip("\n").split("\t") for l in open(STATE) if l.strip()]
    except FileNotFoundError:
        return []


def save(rows):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w") as f:
        f.writelines("\t".join(r) + "\n" for r in rows)


def ssh_host(cmd):
    try:
        toks = shlex.split(cmd)
    except ValueError:
        toks = cmd.split()
    for i, t in enumerate(toks):
        if os.path.basename(t) != "ssh":
            continue
        j = i + 1
        while j < len(toks) and toks[j].startswith("-"):
            j += 2 if toks[j][-1] in SSH_ARG_OPTS and len(toks[j]) == 2 else 1
        if j < len(toks):
            return toks[j]
    return "local"


def is_agy(ev):
    return "toolCall" in ev or "conversationId" in ev or "hookEventName" in ev


def deny(reason, agy):
    if agy:
        print(json.dumps({"decision": "deny", "reason": reason}))
    else:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason}}))
    sys.exit(0)


def pre(ev):
    agy = is_agy(ev)
    if agy:
        tc = ev.get("toolCall", {})
        if tc.get("name") != "run_command":
            print('{"decision": "ask"}')
            return
        args = tc.get("args", {})
        cmd = args.get("CommandLine", "")
        sid = ev.get("conversationId", "")
        bg_flag = bool(args.get("IsDaemon")) or (args.get("WaitMsBeforeAsync", 5000) <= 500)
    else:
        ti = ev.get("tool_input", {})
        cmd = ti.get("command", "")
        sid = ev.get("session_id", "")
        bg_flag = bool(ti.get("run_in_background"))

    # cleanup: docker rm -f / kill / stop watch_*
    killed = set(re.findall(r"watch_[\w.-]+", " ".join(
        m.group(0) for m in re.finditer(r"docker\s+(?:rm|kill|stop)\b[^;&|]*", cmd))))
    if killed:
        save([r for r in load() if r[1] not in killed])

    for run in re.finditer(r"docker\s+run\b[^;&|]*(?:\|[^;&]*)?", cmd):
        seg = run.group(0)
        if not CONSUMER.search(seg):
            continue
        name = re.search(r"--name[ =](watch_[\w.-]+)", seg)
        if not name:
            deny("Kafka consumer in docker needs `--name watch_<x>` so it can be found and killed "
                 "(kafka-watch skill).", agy)
        console = "kafka-console-consumer" in seg
        kcat_consume = re.search(r"\s-C\b", seg)
        if console and "--max-messages" not in seg:
            deny("kafka-console-consumer needs `--max-messages N` (plus `--timeout-ms`) so the JVM "
                 "exits itself. `timeout` alone orphans the container (Nova outage 11-19).", agy)
        if kcat_consume and not re.search(r"\s-(c\s*\d+|e)\b", seg):
            deny("kcat -C needs `-c N` or `-e` so it exits itself.", agy)
        background = (bg_flag or re.search(r"\s-d\b|--detach|nohup", seg)
                      or re.search(r"&\s*$", cmd.strip()))
        if background:
            rows = [r for r in load() if r[1] != name.group(1)]
            rows.append([ssh_host(cmd), name.group(1), sid, time.strftime("%H:%M")])
            save(rows)

    if agy:
        print('{"decision": "ask"}')


def stop(ev):
    agy = is_agy(ev)
    if (ev.get("continuationActive") if agy else ev.get("stop_hook_active")):
        if agy:
            print("{}")
        return
    sid = ev.get("conversationId", "") if agy else ev.get("session_id", "")
    left = [f"{h}: {n} (started {t})" for h, n, s, t in load() if s == sid]
    try:
        out = subprocess.run(["docker", "ps", "--filter", "name=watch_", "--format", "{{.Names}}"],
                             capture_output=True, text=True, timeout=5).stdout.split()
        left += [f"local: {n}" for n in out if f"local: {n}" not in " ".join(left)]
    except Exception:
        pass
    if left:
        reason = (
            "Kafka watchers still running:\n- " + "\n- ".join(left) +
            "\nIf the check is answered: `docker rm -f <name>` on each host, kill local bg shells, "
            "confirm with `docker ps --filter name=watch_`, and say so. "
            "If still needed, say why in one line."
        )
        print(json.dumps({"decision": "continue" if agy else "block", "reason": reason}))
    elif agy:
        print("{}")


if __name__ == "__main__":
    ev = json.load(sys.stdin)
    {"pre": pre, "stop": stop}[sys.argv[1]](ev)
