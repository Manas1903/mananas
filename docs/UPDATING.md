# Keeping copies fresh

We keep our own copies of third-party skills and plugins so that nothing depends on the originals being installed. The cost is that copies go stale. `scripts/sync-upstream.py` handles that.

## How it works

`upstream.json` has one entry per copied item:

```json
{ "path": "plugins/ponytail", "repo": "DietrichGebert/ponytail", "subpath": "", "synced": "<commit we copied>" }
```

Some items also carry `rewrite`, a list of `[regex, replacement]` pairs applied to the upstream text files before they are compared or copied. `egm` needs it: its skills call their own folder through `${CLAUDE_PLUGIN_ROOT}/agents`, `docs` and `resources`, and the names `egm:egm-*`. Inside `mananas` those become `${CLAUDE_PLUGIN_ROOT}/vendor/egm/...` and `mananas:egm-*`. `pr-review-toolkit` gets the same kind of name fix.

| Field | Meaning |
|---|---|
| `path` | Our copy, relative to the repo root |
| `repo` | `owner/name` on GitHub |
| `subpath` | Folder inside that repo ("" = the whole repo) |
| `synced` | Upstream commit our copy matches |
| `rewrite` | Optional text fixes applied to upstream files first |

For each repo the script downloads the default branch once, compares the files under `subpath` with our copy, and reports differences. It compares file contents, not version numbers, so it also catches changes that upstream marketplaces pin or hide.

## Run it

```bash
python3 scripts/sync-upstream.py                    # report only
python3 scripts/sync-upstream.py ponytail egm       # only items with these folder names
python3 scripts/sync-upstream.py --apply            # overwrite changed copies, record new commits
```

Output is a Markdown list, one line per changed item (`+` new files, `-` removed, `~` edited). Use it as the MR description. A full run took about three minutes in testing, mostly downloads. It needs only public GitHub access.

## Review before merging

Do not auto-merge an update. Plugins carry hooks, MCP config and agents that run on every teammate's machine. In the first test run, `caveman` had 1,895 new files and `datadog` had a changed `.dd_claude-code_mcp.json`. For each changed plugin check:

- `hooks/` and `*.json` hook files: what do they run now?
- MCP config (`.mcp.json`, `.dd_claude-code_mcp.json`): did a server URL change?
- `.claude-plugin/plugin.json`: new hooks, agents or permissions?
- Size: a jump in file count means a restructure.

## Run it every 30 days

The repo does not schedule itself. Options:

| Option | Notes |
|---|---|
| GitLab scheduled pipeline | A monthly cron job that runs the script with `--apply` on a branch and opens an MR. Needs a runner that can reach GitHub and a token allowed to create MRs. |
| Cron on a company machine | Same script, plus `glab mr create`. |
| By hand | Run it monthly and open the MR yourself. |

GitHub allows 60 unauthenticated API calls per hour per IP. A run uses one per upstream repo (16 now), so a shared runner could hit the limit.

## Rules for tracked copies

- **Never hand-edit a tracked folder.** `--apply` overwrites it.
- To customize one, copy it under a new name and delete its entry from `upstream.json`.
- Our own skills (`airflow`, `gitlab`, `kafka-watch`, `design-md`), the agents and the hook have no upstream and are not tracked.
- `vendor/` and every folder listed in `upstream.json` are generated from upstream. Fix problems by changing the item's `rewrite`, not the files.
- `reverse-engineer-anything` and the Anthropic account skills have no GitHub repo we know of, so they are not tracked.

## Add an upstream

Add an entry to `upstream.json` with `"synced": "new"`, then run `python3 scripts/sync-upstream.py --apply <name>`. A missing `path` is created and filled for you. Run the script once more with no flags (it should report nothing), then `python3 scripts/build-catalog.py` and `claude plugin validate plugins/mananas`.
