# Contributing

## Add a skill of our own

1. Make `plugins/mananas/skills/<name>/SKILL.md` with frontmatter:

   ```markdown
   ---
   name: <name>
   description: One sentence. When to use it, in the words people would say.
   ---
   ```

2. Keep the description short. Descriptions are loaded into every session; the body is not.
3. Add `disable-model-invocation: true` to the frontmatter if it should only run when someone types it.
4. Put long reference material in a separate file next to `SKILL.md` and link to it.
5. Run `python3 scripts/build-catalog.py` and `claude plugin validate .`.

## Add an agent or a hook

Agents go in `plugins/mananas/agents/<name>.md`, and must also be listed under `agents` in `plugins/mananas/.claude-plugin/plugin.json`: a list there replaces the default folder scan. Hooks go in `plugins/mananas/hooks/hooks.json`; reference scripts with `${CLAUDE_PLUGIN_ROOT}`. A hook runs for everyone who installs the plugin, so say so in the MR.

## Park or enable a skill

Parked skills live in `plugins/mananas/skills-parked/` and do not load. Move a folder into `skills/` to enable it, and back to park it. If the skill is listed in `upstream.json`, change its `path` there too, or the updater recreates it at the old place. Run the catalog script afterwards.

## Before you commit

- No secrets: tokens, passwords, API keys, `.env`, `.pem`, key files. `.gitignore` blocks the common ones, but check anyway.
- No customer or employee personal data, production data, or logs. The Cyber Security Team's rules apply to this repo.
- No personal paths or names. Write `<DE>`, not `~/DE` or `/home/<you>/DE`. Write "the owner" or "the user", not a name.
- Internal hostnames and procedures are fine here and nowhere outside company systems.
- Do not edit folders listed in `upstream.json`; see [UPDATING.md](UPDATING.md).
- Regenerate the catalog and run `claude plugin validate .`.
