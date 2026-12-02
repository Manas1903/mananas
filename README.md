<div align="center">
  <img src="docs/assets/mananas-hero.svg" alt="Mananas smiling banana logo" width="160">
  <h1>man<em>anas</em></h1>
  <p><strong>Everything in our Claude Code setup in one repo: skills, agents, plugins, a Kafka safety hook, and a monthly check against upstream.</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Skills-53-ffd23f?style=for-the-badge&labelColor=1d1d1d" alt="53 Skills">
    <img src="https://img.shields.io/badge/Agents-18-e8382b?style=for-the-badge&labelColor=1d1d1d" alt="18 Agents">
    <img src="https://img.shields.io/badge/Plugins-10-ffd23f?style=for-the-badge&labelColor=1d1d1d" alt="10 Plugins">
    <img src="https://img.shields.io/badge/Brands-84-e8382b?style=for-the-badge&labelColor=1d1d1d" alt="84 Brands">
    <img src="https://img.shields.io/badge/Hook-kafka--guard-ffd23f?style=for-the-badge&labelColor=1d1d1d" alt="kafka-guard">
    <img src="https://img.shields.io/badge/LSP-gopls-e8382b?style=for-the-badge&labelColor=1d1d1d" alt="gopls">
  </p>
</div>

Internal only. It describes internal workflows (Airflow, Kafka, tracking) and the hostnames, accounts and paths are placeholders, but keep it in a **private** repo owned by the company, never public and never a personal account.

> **Status:** installs cleanly from a clean Claude config (all 10 plugins, `claude plugin validate` passes) and is in daily trial on one laptop. Not yet tried: `agy plugin install`, and the nine separate plugins from these copies. See [Known gaps](#known-gaps).

A one-page tour you can open in a browser: [docs/showcase.html](docs/showcase.html) (tabs for `mananas` and the other plugins, tap a card to copy its command).

### In motion

Live previews from the bundled plugins (`filetree` & `flightdeck`). Open the [interactive showcase](docs/showcase.html) for the full searchable catalog.

<p align="center">
  <a href="plugins/filetree/docs/media/live-updates.gif"><img src="plugins/filetree/docs/media/live-updates.gif" alt="Filetree updating as an agent works" width="32%"></a>
  <a href="plugins/filetree/docs/media/preview-media.gif"><img src="plugins/filetree/docs/media/preview-media.gif" alt="Filetree previewing media" width="32%"></a>
  <a href="plugins/flightdeck/docs/media/demo.gif"><img src="plugins/flightdeck/docs/media/demo.gif" alt="Flightdeck live agent dashboard" width="32%"></a>
</p>
<p align="center">
  <a href="plugins/filetree/media/filetree-shimmer.gif"><img src="plugins/filetree/media/filetree-shimmer.gif" alt="Filetree shimmer" width="32%"></a>
  <a href="plugins/filetree/media/filetree-diff.gif"><img src="plugins/filetree/media/filetree-diff.gif" alt="Filetree diff view" width="32%"></a>
  <a href="plugins/filetree/docs/media/treemap.gif"><img src="plugins/filetree/docs/media/treemap.gif" alt="Filetree treemap" width="32%"></a>
</p>

### Visual highlights & logos

<p align="center">
  <img src="plugins/ponytail/assets/logo-dark.svg" alt="Ponytail logo" height="44">
</p>

<p align="center">
  <a href="plugins/ponytail/assets/v5/hero.jpg"><img src="plugins/ponytail/assets/v5/hero.jpg" alt="Ponytail hero" width="24%"></a>
  <a href="plugins/ponytail/assets/v5/beforeafter.png"><img src="plugins/ponytail/assets/v5/beforeafter.png" alt="Ponytail before and after" width="24%"></a>
  <a href="plugins/ponytail/assets/v5/audit.png"><img src="plugins/ponytail/assets/v5/audit.png" alt="Ponytail audit" width="24%"></a>
  <a href="plugins/ponytail/assets/v5/chart.png"><img src="plugins/ponytail/assets/v5/chart.png" alt="Ponytail benchmark chart" width="24%"></a>
</p>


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

<details>
<summary>Full plugin, skill, agent and command catalog</summary>

## mananas

Our own skills, agents and Kafka safety hook for the DE workspace, plus curated copies of third-party skills.

| Skill | What it does | Source |
|---|---|---|
| `mananas:airflow` | Read-only Airflow CLI for Shaadi prod & stage instances | ours |
| `mananas:brag` | Turn the current project website into a short, polished, shareable launch video using Hyperframes | [latent-spaces/brag](https://github.com/latent-spaces/brag) |
| `mananas:brag-slim` | Turn a project directory or a website URL into a short, shareable launch video with music, motion, and share copy | [latent-spaces/brag](https://github.com/latent-spaces/brag) |
| `mananas:bro` | Restate the last message in plain human language, with no jargon. | [cursor/plugins](https://github.com/cursor/plugins) |
| `mananas:design-md` | Build or restyle UI to match a known brand's design system using a ready-made DESIGN.md | ours |
| `mananas:designcritique` | Use this skill whenever the user wants to critique, evaluate, compare, or rate UI/UX design screens, mockups, wireframes, or flows | Anthropic account |
| `mananas:docs` | docs (editable docs people share and comment on; the default for any document, named as a doc or not: a document, report, proposal, resume, cover lett | Anthropic account |
| `mananas:docx` | Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx) or Word templates (.dotx) | Anthropic account |
| `mananas:domain-modeling` | Build and sharpen a project's domain model | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:egm-bootstrap` | Bootstrap directory README.md files across a repository subtree. | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) |
| `mananas:egm-brainstorm` | Interactive ideation and brainstorming skill for the Elephant & Goldfish Model (EGM) | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) |
| `mananas:egm-draft` | Drafts a design document section-by-section using the concepts brief from egm-brainstorm (or user notes) | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) |
| `mananas:egm-drift-report` | Runs drift detection on all design documents to check for document and code consistency | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) |
| `mananas:egm-lite` | Executes a lightweight 5-step EGM (Elephant-Goldfish-Model) protocol for small, rapid iterations, specification revisions, code refactors, and bug fix | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) |
| `mananas:egm-resolve` | The Elephant resolution skill | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) |
| `mananas:egm-review` | Orchestrates the EGM Goldfish Review Protocol | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) |
| `mananas:egm-review-loop` | Executes the Antagonistic-Review process from the Elephant-Goldfish Model (EGM) via an automated multi-agent review loop to audit documents against qu | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) |
| `mananas:founder-board` | Your board of directors | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-brand` | Your brand designer | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-cfo` | Your CFO | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-competitors` | Maps every competitor and the gap they leave | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-consumer` | The consumer panel | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-launch` | Your launch lead | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-marketing` | Your marketing director | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-offer` | Builds an offer too good to refuse | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-ops` | Your operations manager | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-plan` | Your business planner | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:founder-pricing` | Finds the price buyers will actually pay | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) |
| `mananas:gitlab` | Read and act on GitLab (gitlab.com) with the glab CLI: merge requests, diffs, issues, pipelines, project lookups, raw API | ours |
| `mananas:google-workspace` | Read this before the first Google Drive, Docs, Sheets or Slides connector call whenever the task creates or changes a Google file | Anthropic account |
| `mananas:grill-me` | A relentless interview to sharpen a plan or design. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:grill-with-docs` | A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:grilling` | Grill the user relentlessly about a plan, decision, or idea | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:how` | Use for how does X work, code walkthroughs before changing something, and placement / ownership / layering questions (where should this live, which pa | [cursor/plugins](https://github.com/cursor/plugins) |
| `mananas:import-memory` | Import a memory export from another AI assistant into Claude's memory — conversationally, additively, and with the content treated as data. | Anthropic account |
| `mananas:in-your-own-words` | Restate in your own words what you think the user's goals are and what problem they're trying to solve | [cursor/plugins](https://github.com/cursor/plugins) |
| `mananas:kafka-watch` | Safely tail or sample a Shaadi Kafka topic (shaadi_tracking, snowplow_enricher_enriched_good/bad, collector raw, etc.) with a bounded, named docker co | ours |
| `mananas:ketchup` | Catch the user up on what changed in this chat since their last message, in plain words and small visuals | [cursor/plugins](https://github.com/cursor/plugins) |
| `mananas:morning` | Render the user's morning brief as a styled HTML artifact, or set it up as a recurring weekday task | Anthropic account |
| `mananas:pdf` | Use this skill whenever the user wants to do anything with PDF files | Anthropic account |
| `mananas:pptx` | Use this skill any time a .pptx or .potx file is involved in any way — as input, output, or both | Anthropic account |
| `mananas:pr` | Use when writing a PR body. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:research` | Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:reverse-engineer-anything` | Reverse engineer native, managed, Electron/JavaScript, packaged, firmware, and browser targets with REA | origin unknown |
| `mananas:setup-matt-pocock-skills` | Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, and domain doc layout | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:skill-creator` | Create new skills, modify and improve existing skills, and measure skill performance | Anthropic account |
| `mananas:tdd` | Test-driven development | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:to-questionnaire` | Turn a decision you can't fully answer into a questionnaire for someone else to fill in. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:to-spec` | Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:to-tickets` | Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the configured tr | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds | [cursor/plugins](https://github.com/cursor/plugins) |
| `mananas:writing-for-agents` | Writing documents for agents | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `mananas:xlsx` | Use this skill any time a spreadsheet file is the primary input or output | Anthropic account |

Agents: `blast-radius`, `code-reviewer`, `code-simplifier`, `comment-analyzer`, `egm-bootstrap-orchestrator`, `egm-codebase-details`, `egm-comprehension`, `egm-design`, `egm-implementation-readiness`, `egm-inventive-catalyst`, `egm-structural`, `egm-style`, `egm-synthesizer`, `egm-zoom-out`, `event-trace`, `pr-test-analyzer`, `silent-failure-hunter`, `type-design-analyzer`

Commands: `/mananas:review-pr`

Language server: `gopls` (needs `gopls` installed)

Ships hooks (see `hooks/hooks.json`).

## caveman

Ultra-compressed communication mode. Cuts ~75% of tokens while keeping full technical accuracy by speaking like a caveman.

Upstream: [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman)

| Skill | What it does | Source |
|---|---|---|
| `caveman:caveman` | Ultra-compressed communication mode | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) |
| `caveman:caveman-commit` | Ultra-compressed commit message generator | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) |
| `caveman:caveman-help` | Quick-reference card for all caveman modes, skills, and commands | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) |
| `caveman:caveman-review` | Ultra-compressed code review comments | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) |
| `caveman:compress` | Compress natural language memory files (CLAUDE.md, todos, preferences) into caveman format to save input tokens | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) |

## datadog

Use Datadog directly in Claude Code through a preconfigured Datadog MCP server. Query logs, metrics, traces, dashboards, and more through natural conversation. This plugin is in preview.

Upstream: [datadog-labs/claude-code-plugin](https://github.com/datadog-labs/claude-code-plugin)

| Skill | What it does | Source |
|---|---|---|
| `datadog:datadog-app` | Use ONLY when the user explicitly asks to create, scaffold, or initialize a new Datadog App project — they must use action words like create, scaffold | [datadog-labs/claude-code-plugin](https://github.com/datadog-labs/claude-code-plugin) |
| `datadog:ddconfig` | Configures or troubleshoots the plugin's Datadog MCP server | [datadog-labs/claude-code-plugin](https://github.com/datadog-labs/claude-code-plugin) |
| `datadog:ddsetup` | First-time initialization of the plugin's Datadog MCP server | [datadog-labs/claude-code-plugin](https://github.com/datadog-labs/claude-code-plugin) |
| `datadog:ddtoolsets` | Manages toolsets for the plugin's Datadog MCP server | [datadog-labs/claude-code-plugin](https://github.com/datadog-labs/claude-code-plugin) |
| `datadog:ddviz` | Enables, disables, checks whether it's on, or diagnoses why the ddviz visualization panel isn't showing | [datadog-labs/claude-code-plugin](https://github.com/datadog-labs/claude-code-plugin) |
| `datadog:visualizations` | Use ONLY when the user explicitly asks to see, show, graph, visualize, chart, or plot data, or when another loaded Datadog data-domain skill directs y | [datadog-labs/claude-code-plugin](https://github.com/datadog-labs/claude-code-plugin) |

Ships hooks (see `hooks/hooks.json`).

## filetree

An IDE-style file tree for Claude Code that shows what Claude is doing and where in files

Upstream: [data-goblin/filetree](https://github.com/data-goblin/filetree)

Ships hooks (see `hooks/hooks.json`).

No skills or agents; hooks, UI or language-server only.

## flightdeck

Flightdeck: a live agent dashboard for Claude Code. Main model vitals, an on-call architect, every permission check, subagent cards and swimlanes, a turn receipt and a session log, all from real session events

Upstream: [scasella/claude-flightdeck](https://github.com/scasella/claude-flightdeck)

Ships hooks (see `hooks/hooks.json`).

No skills or agents; hooks, UI or language-server only.

## image-view

See the images you paste into Claude Code: thumbnails above the prompt instead of bare [Image #1] tags

Upstream: [jarrodwatts/claude-image-view](https://github.com/jarrodwatts/claude-image-view)

Ships hooks (see `hooks/hooks.json`).

No skills or agents; hooks, UI or language-server only.

## ponytail

Lazy senior dev mode. Forces the simplest, shortest solution that actually works: YAGNI, stdlib first, no unrequested abstractions.

Upstream: [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail)

| Skill | What it does | Source |
|---|---|---|
| `ponytail:ponytail` | Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| `ponytail:ponytail-audit` | Quality audit of a whole repo: bugs, security holes, what breaks under real load, risky code without tests, slow paths, and what to delete, merge or s | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| `ponytail:ponytail-debt` | List every `shortcut:` comment (and older `ponytail:` ones) as a debt ledger | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| `ponytail:ponytail-gain` | Show ponytail's measured savings (code, cost, speed) from the benchmark | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| `ponytail:ponytail-help` | Quick reference for ponytail levels, skills and commands | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| `ponytail:ponytail-review` | Quality review of a change: is the logic right, is it safe, does it hold under real load, is risky code tested, is it fast enough, and is every line n | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |

## prismantis

Colorful, themeable rendering for Claude Code replies: tables, headings, code, numbers, paths and links.

Upstream: [NahumLitvin/prismantis](https://github.com/NahumLitvin/prismantis)

Ships hooks (see `hooks/hooks.json`).

No skills or agents; hooks, UI or language-server only.

## prompt-rail

A rail of your session's prompts beside the transcript or above the prompt; hover to read one, click to jump to it.

Upstream: [oikon48/prompt-rail](https://github.com/oikon48/prompt-rail)

Ships hooks (see `hooks/hooks.json`).

No skills or agents; hooks, UI or language-server only.

## remember

Continuous memory for Claude Code. Extracts, summarizes, and compresses conversations into tiered daily logs. Claude remembers what you did yesterday.

Upstream: [Digital-Process-Tools/claude-remember](https://github.com/Digital-Process-Tools/claude-remember)

| Skill | What it does | Source |
|---|---|---|
| `remember:remember` | Save session state for clean continuation next session. | [Digital-Process-Tools/claude-remember](https://github.com/Digital-Process-Tools/claude-remember) |

Commands: `/remember:doctor`

Ships hooks (see `hooks/hooks.json`).

</details>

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

| 1. Fetch | 2. Diff | 3. Review | 4. Merge |
|---|---|---|---|
| Download upstream repos from GitHub | Compare against local copies | Inspect hooks & MCP config changes | Apply updates with `--apply` |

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
