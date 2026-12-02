# mananas

Everything in our Claude Code setup in one repo: skills, agents, plugins, a Kafka safety hook, and a monthly check against the upstream projects we copied from.

Internal only. It describes internal workflows (Airflow, Kafka, tracking) and the hostnames, accounts and paths are placeholders, but keep it in a **private** repo owned by the company, never public and never a personal account.

> **Status:** installs cleanly from a clean Claude config (all 10 plugins, `claude plugin validate` passes) and is in daily trial on one laptop. Not yet tried: `agy plugin install`, and the nine separate plugins from these copies. See [Known gaps](#known-gaps).

A one-page tour you can open in a browser: [docs/showcase.html](docs/showcase.html) (tabs for `mananas` and the other plugins, tap a card to copy its command).

## What is inside

One main plugin, **`mananas`**, holds everything you call by name, so it all shows up as `mananas:<name>`:

| Part | Count | Examples |
|---|---|---|
| Skills | 53 | `mananas:grill-with-docs`, `mananas:airflow`, `mananas:egm-draft`, `mananas:founder-cfo` |
| Agents | 18 | `blast-radius`, `event-trace`, 10 `egm-*` reviewers, 6 PR reviewers |
| Command | 1 | `/mananas:review-pr` |
| Hook | 1 | `kafka-guard` |
| Language server | 1 | `gopls` (Go; needs `gopls` installed) |
| Reference data | 84 brands | `vendor/design-md`, used through `mananas:design-md` |

Nine plugins stay separate because they run code (hooks, scripts, terminal UI) that cannot live inside another plugin. Their skills keep their own prefix, for example `ponytail:ponytail-audit`:

`caveman`, `ponytail`, `remember`, `datadog`, `prismantis`, `flightdeck`, `filetree`, `image-view`, `prompt-rail`.

Every skill, agent and plugin with its one-line purpose and its source: [docs/CATALOG.md](docs/CATALOG.md).

## Layout

```text
mananas/
├── README.md
├── upstream.json                  each copied item -> GitHub repo, folder, commit, text fixes
├── .claude-plugin/
│   └── marketplace.json           lists the 10 plugins
├── plugins/
│   ├── mananas/                   the main plugin
│   │   ├── .claude-plugin/plugin.json   registers agents, command, language server
│   │   ├── skills/                53 skills, loaded as mananas:<name>
│   │   ├── skills-parked/         kept but not loaded
│   │   ├── agents/                blast-radius, event-trace
│   │   ├── hooks/                 kafka-guard
│   │   └── vendor/                files the skills and agents read at run time; never hand-edit
│   │       ├── egm/               reviewer agents, personas, docs, resources
│   │       ├── pr-review-toolkit/ PR reviewer agents, review-pr command
│   │       └── design-md/         84 brand design systems
│   └── caveman/ ponytail/ remember/ datadog/
│       prismantis/ flightdeck/ filetree/ image-view/ prompt-rail/     whole copies, own names
├── scripts/
│   ├── sync-upstream.py           compare copies with upstream; --apply to update
│   ├── build-catalog.py           regenerate docs/CATALOG.md
│   └── trial.py                   on/off: park the originals on one laptop and try mananas
└── docs/
    ├── INSTALL.md
    ├── UPDATING.md
    ├── CONTRIBUTING.md
    ├── CATALOG.md                 generated
    └── showcase.html              interactive one-page tour, open in a browser
```

## Quick start

```bash
/plugin marketplace add <this repo>
/plugin install mananas@mananas
```

The nine separate plugins install the same way (`/plugin install ponytail@mananas`). Full steps, including trying it without installing and moving off the originals: [docs/INSTALL.md](docs/INSTALL.md).

## Start here

| When you want to | Use |
|---|---|
| Stress-test a plan, and write the ADRs and glossary as you go | `mananas:grill-with-docs` |
| Write a design doc, then have fresh-eyes reviewers attack it | `mananas:egm-draft`, then `mananas:egm-review` |
| Turn a decision you cannot answer alone into questions for someone else | `mananas:to-questionnaire` |
| Catch up after being away, or after a limit reset | `mananas:ketchup` |
| Understand a subsystem, or why it was built that way | `mananas:how`, `mananas:why` |
| Work with GitLab MRs, issues and pipelines | `mananas:gitlab` |
| Inspect Airflow (read-only) | `mananas:airflow` |
| Watch a Kafka topic safely | `mananas:kafka-watch` |
| Check what breaks before changing a service | agent `blast-radius` |
| Trace why a tracking event is missing | agent `event-trace` |
| Build a UI that matches a known brand | `mananas:design-md <brand>` |
| Test a business idea (board, CFO, pricing, 100-buyer panel) | `mananas:founder-board` and the other `founder-*` skills |

## Staying up to date

`scripts/sync-upstream.py` downloads each upstream repo straight from GitHub, compares files, and reports what changed. Run it about every 30 days and review the result before merging: plugins carry hooks and MCP config that run on everyone's machine. How it works, how to schedule it, and the rules for tracked copies: [docs/UPDATING.md](docs/UPDATING.md).

## Known gaps

- **Placeholders to fill in.** Skills and agents write `<DE>` for your workspace root and `<prod-ec2>`, `<stage-ec2>`, `<prod-kafka-broker>` for hosts. Set them up yourself; the repo has no hostnames or accounts. `event-trace` also uses an `rs-query` helper that is not in this repo.
- **The agents need a DE workspace.** `blast-radius` and `event-trace` read `<DE>/docs/SYSTEM.md` and `graph.py`. They are not in this repo.
- **`kafka-guard` is on for everyone** who installs `mananas`.
- **Not yet tried:** `agy plugin install`, and the nine separate plugins installed from these copies. Validation and a clean-config install check the manifests; skills and agents were exercised only through the daily trial.
- **Session cost.** `mananas` adds about 7,200 tokens to every session (measured with `claude plugin details mananas@mananas`): roughly 5,250 for the 53 skills and 2,020 for the 18 agents. Even manual-only skills cost 30 to 100 tokens each. The 11 `founder-*` skills are about 1,600 of that and are not DE work; move them to `skills-parked/` if you do not use them.
- **Anthropic account skills** (`morning`, `docx`, ...) are copied here, but your account also syncs its own. Switch the synced ones off in claude.ai or every skill shows twice.
- **`brag`** builds on Hyperframes, which this repo does not bring along.

## Contributing

Short rules (no secrets, no personal paths, regenerate the catalog): [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).
