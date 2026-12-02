---
name: gitlab
description: Read and act on GitLab (gitlab.com) with the glab CLI: merge requests, diffs, issues, pipelines, project lookups, raw API. Use when the user mentions an MR (!123), a GitLab issue, a pipeline, a GitLab project or repo path, or asks to review/comment on a merge request.
argument-hint: "<mr|issue|ci|api> [project path or id]"
---

# gitlab

Use `glab` (logged in as `<username>` on gitlab.com; `glab auth status` shows a harmless "Invalid token" warning, ignore it). Add `-R group/project` outside a clone.

## Merge requests

```bash
glab mr list -R <proj> [--assignee=@me | --author <u> | --all]
glab mr view <iid> -R <proj> [--comments]
glab mr diff <iid> -R <proj>            # big: pipe to head, or review file by file
glab mr note <iid> -R <proj> -m "text"  # comment
```

Review big MRs per file: `glab api projects/<urlencoded%2Fpath>/merge_requests/<iid>/changes` then pick files. Do not dump the whole diff.

## Issues and CI

```bash
glab issue list|view <iid> -R <proj>
glab ci status -R <proj> [-b <branch>]
glab ci view / glab ci trace <job> -R <proj>
```

## Anything else

```bash
glab api projects/<id-or-urlencoded-path>/<endpoint>      # GET
glab api -X POST ... -f key=value                         # write: confirm with user first
```

Trim output with `| python3 -c` or `--jq`-style filtering; paginate with `--paginate`.

## Rules

- Writes (comment, create/update MR or issue, merge, pipeline retry) only on explicit user ask.
- Never print the token or read `~/.config/glab-cli/config.yml`.
- Commit/push rules from AGENTS.md still apply: no push without an explicit "push it".
