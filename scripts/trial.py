#!/usr/bin/env python3
"""Switch this laptop between the original skills/plugins and the mananas plugin.

    scripts/trial.py on     park the originals, install mananas from this folder
    scripts/trial.py off    put everything back

Only touches ~/.claude/settings.json (after a backup), ~/.claude/skills symlinks and ~/.config/af/.env.
Restart Claude Code afterwards.
"""
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()
SETTINGS = HOME / ".claude" / "settings.json"
SKILLS = HOME / ".claude" / "skills"
PARK = HOME / ".claude" / "skills-og-parked"
STATE = HOME / ".claude" / "mananas-trial.json"
PLUGINS = ["pr-review-toolkit@claude-plugins-official", "mattpocock-skills@claude-plugins-official",
           "egm@egm", "brag@brag", "gopls-lsp@claude-plugins-official"]
LINKS = ["airflow", "gitlab", "kafka-watch", "bro", "how", "why", "ketchup", "in-your-own-words",
         "reverse-engineer-anything"]
AF_ENV = HOME / ".config" / "af" / ".env"
AF_ORIG = HOME / ".agents" / "skills" / "airflow" / ".env"
GUARD = "kafka-guard.py"


def load() -> dict:
    return json.loads(SETTINGS.read_text())


def save(s: dict) -> None:
    SETTINGS.write_text(json.dumps(s, indent=2) + "\n")


def on() -> None:
    if STATE.exists():
        sys.exit("trial is already on (run `off` first)")
    s = load()
    backup = SETTINGS.with_name(f"settings.json.bak-trial-{datetime.now():%Y%m%d-%H%M}")
    shutil.copy2(SETTINGS, backup)
    state = {"backup": str(backup), "plugins": {}, "hooks": {}, "links": [], "af_env": False}
    for p in PLUGINS:
        if p in s.get("enabledPlugins", {}):
            state["plugins"][p] = s["enabledPlugins"][p]
            s["enabledPlugins"][p] = False
    for event, groups in list(s.get("hooks", {}).items()):
        kept = []
        for g in groups:
            hooks = [h for h in g.get("hooks", []) if GUARD not in h.get("command", "")]
            if len(hooks) != len(g.get("hooks", [])):
                state["hooks"].setdefault(event, []).append({**g, "hooks": [h for h in g["hooks"] if GUARD in h.get("command", "")]})
            if hooks:
                kept.append({**g, "hooks": hooks})
        s["hooks"][event] = kept
        if not kept:
            del s["hooks"][event]
    save(s)
    PARK.mkdir(exist_ok=True)
    for name in LINKS:
        link = SKILLS / name
        if link.is_symlink():
            link.rename(PARK / name)
            state["links"].append(name)
    if AF_ORIG.exists() and not AF_ENV.exists():
        AF_ENV.parent.mkdir(parents=True, exist_ok=True)
        AF_ENV.symlink_to(AF_ORIG)
        state["af_env"] = True
    STATE.write_text(json.dumps(state, indent=2))
    run = lambda *a: subprocess.run(["claude", "plugin", *a], check=False)
    run("marketplace", "add", str(ROOT))
    run("install", "mananas@mananas")
    print(f"trial ON. backup: {backup}. Restart Claude Code.")


def off() -> None:
    if not STATE.exists():
        sys.exit("trial is not on")
    state = json.loads(STATE.read_text())
    s = load()
    for p, v in state["plugins"].items():
        s.setdefault("enabledPlugins", {})[p] = v
    for event, groups in state["hooks"].items():
        s.setdefault("hooks", {}).setdefault(event, []).extend(groups)
    save(s)
    for name in state["links"]:
        if (PARK / name).is_symlink():
            (PARK / name).rename(SKILLS / name)
    if state["af_env"] and AF_ENV.is_symlink():
        AF_ENV.unlink()
    subprocess.run(["claude", "plugin", "uninstall", "mananas@mananas"], check=False)
    STATE.unlink()
    print("trial OFF. Restart Claude Code.")


if __name__ == "__main__":
    {"on": on, "off": off}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
