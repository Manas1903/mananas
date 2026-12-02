# Install

## Try it without installing

```bash
claude --plugin-dir <path to this repo>/plugins/mananas
```

Loads the `mananas` plugin for that one session. The flag can be repeated, so add one `--plugin-dir` per separate plugin you want to try. Your originals may still be installed, so every skill can show twice while you test.

## Install

```bash
/plugin marketplace add <this repo>      # a path or the GitLab URL
/plugin install mananas@mananas
```

Nine plugins stay separate, because they run hooks or terminal UI code. Install only the ones you use:

```bash
/plugin install caveman@mananas
/plugin install ponytail@mananas
/plugin install remember@mananas
/plugin install datadog@mananas
/plugin install prismantis@mananas
/plugin install flightdeck@mananas
/plugin install filetree@mananas
/plugin install image-view@mananas
/plugin install prompt-rail@mananas
```

Start a new session afterwards. After installing, `claude plugin details <name>` shows a plugin's components and projected token cost.

### Open the tour

`docs/showcase.html` is a standalone page: open it in a browser. It lists every skill and agent and copies a command when you tap a card.

### Antigravity (`agy`)

```bash
agy plugin install <this repo url>
```

Not yet tried. `agy plugin validate` reports no `plugin.json` at the repo root, because the root is a marketplace.

## Per-person setup

| Needed for | What to do |
|---|---|
| `airflow` skill | Create `~/.config/af/.env` (mode 600) with your own login. Variable names: `plugins/mananas/skills/airflow/.env.example`. Never commit the real file. |
| `gitlab` skill | Install `glab` and run `glab auth login --hostname gitlab.com`. |
| `kafka-watch` | SSH access to a prod EC2 and a stage EC2 that can reach Kafka. Set up your own aliases and put them where the skill says `<prod-ec2>` and `<stage-ec2>`. |
| agents `blast-radius`, `event-trace` | A DE workspace (the skills call it `<DE>`) with `docs/SYSTEM.md` and `docs/graph.py`. |
| `datadog` plugin | Sign in when its MCP server asks. |
| `brag` skills | Hyperframes installed separately. |
| `gopls` language server | `gopls` on your PATH. |
| `founder-*` skills | Python 3.8 or newer. They write results into a `founder/` folder in the working directory. |

## Moving off the originals

Do not keep an original next to its copy here, or every skill shows twice.

1. Install from this repo and check the skills, agents and hook load. `scripts/trial.py on` does steps 1 to 5 for the plugins and skills listed at the top of that script (edit the lists to match your laptop); `scripts/trial.py off` puts everything back. Restart Claude Code after either.
2. Create `~/.config/af/.env`.
3. Uninstall the originals (`/plugin uninstall <name>@<old marketplace>`). `mananas` now carries `egm`, `brag`, `pr-review-toolkit`, `gopls-lsp` and the `mattpocock-skills` you use, so uninstall those too. Reinstall the nine separate plugins from this repo.
4. Delete the bare copies in `~/.agents/skills` and `~/.claude/skills`.
5. Remove the `kafka-guard` entries from `~/.claude/settings.json`, or the hook runs twice.
6. Update `AGENTS.md` and any notes that name skills without the `mananas:` prefix.

Not covered by this repo, so keep them: skills built into Claude Code, MCP servers and connector logins, and the Anthropic account skills (switch the synced copies off in claude.ai instead).

## Uninstall

```bash
/plugin uninstall mananas@mananas
/plugin marketplace remove mananas
```
