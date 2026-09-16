---
name: review-code-comments
description: 'Reviews and fixes code comments, docstrings and JSDoc in the code changed on the current git branch, applying the code-comments skill with parallel subagents split by module, then reports deletions, edits and relocated facts. Use when the user asks to review, clean up, strip, reduce, audit or fix comments; before opening a PR; after finishing a feature; or whenever the user says "check the comments", "too many comments", "comment cleanup" or similar. Requires the code-comments skill.'
license: MIT
metadata:
    tags: "Code Comments, Code Review, Git, Subagents, Code Quality"
    category: "engineering"
---

# review-code-comments

Reviews every comment in the code the current branch changed, fixes each one according to the `code-comments` skill, and reports the result. Subagents do the per-module work in parallel. The main agent scopes, partitions, reconciles across modules, verifies, and reports.

Rules of the `code-comments` skill are authoritative for every decision about a single comment. This skill decides scope, division of labour, and reporting.

## 1. Preconditions

1. Read `code-comments/SKILL.md`. Stop and tell the user if it is absent.
2. Run `git status --porcelain`. Require a clean tree. If dirty, ask the user to commit or stash first. Every diff produced after this point is attributable to the review, and step 5 depends on that.
3. Resolve the base branch: the user's argument, else `origin/main`, `origin/master`, `main`, `master`, in that order, taking the first that exists. The comparison point is the merge base of `<base>` and `HEAD`; the `<base>...HEAD` range in step 2 computes it.

## 2. List the changed files

```
git diff --numstat --diff-filter=d <base>...HEAD --
```

The three-dot range diffs from the merge base of `<base>` and `HEAD`. The trailing `--` prevents `HEAD` being read as a path when a file of that name exists.

One line per added or modified file: added lines, deleted lines, path. Drop binaries (`-` in both counts), lockfiles, generated or vendored code, and applied migrations, judging by path. Do not open the files. What a reviewer examines inside a file is defined once, in `agents/comment-reviewer.md`, and applies to subagents and to you when you review inline.

## 3. Partition

Do the work inline, without subagents, when the list has at most 5 files or at most 300 changed lines. Inline means you follow the boundaries and scope in `agents/comment-reviewer.md` yourself for the whole list.

Otherwise partition:

1. Group files by module: the first one or two path components, whichever matches how the repo is organised. Decide from paths and the numstat counts alone.
2. Merge small groups until each chunk has roughly 200 to 400 changed lines or at most 8 files.
3. Split a group larger than 400 lines by file.
4. Cap at 6 chunks. Above that, run in waves of 6.
5. A file belongs to exactly one chunk. Subagents edit disjoint file sets, so their writes never conflict.

## 4. Dispatch subagents

Spawn one `comment-reviewer` agent per chunk (`agents/comment-reviewer.md`, install it under `.pi/agents/`). Its frontmatter pins a Sonnet-class model, preloads the `code-comments` skill into its system prompt, appends to the parent system prompt so your communication rules carry over, and grants `edit` without `write`. Deciding which layer owns a fact and whether a comment guards a real invariant is judgement work; a smaller model deletes real invariants that look like narration, and that failure is silent.

Fill `references/subagent-prompt.md` with the chunk's file list and the base ref, and pass it as `prompt`. Run all chunks of a wave in parallel with `run_in_background: true`, then collect each with `get_subagent_result`. Reviewers read whatever context they need across the repo and write only to their own files.

Wait for every subagent in the wave before proceeding.

## 5. Reconcile and verify

**Cross-chunk duplicates.** Collect the "kept" lists from all reports. Two entries stating the same guarantee or constraint in different files are one fact written twice. Keep the entry whose file is the owner per the `code-comments` owner table and delete the other. Do this edit yourself.

**Relocations.** Collect every "removed, belongs at" entry. When the destination is a file in scope, confirm the fact is present there; add the one line if it is missing. When the destination is the PR description or commit message, collect the sentence for the report. When the destination is a test name, note the test in the report. Do not write PR descriptions or rename tests without the user asking.

**Code untouched.** Run `git diff --stat` and `git diff`. Every changed line is a comment, a docstring, or blank-line removal left by a deleted comment. Any changed code line is a defect: revert that hunk with `git checkout -p` or by hand, and record the chunk for escalation.

**Build still green.** Run the project's formatter check and linter on changed files when they exist (`prettier --check`, `eslint`, `ruff`, `pydocstyle`, `golangci-lint`, or whatever the repo configures). A docstring-presence rule that now fails means a required one-sentence docstring was removed; restore the single effect sentence per the `code-comments` linter clause.

**Escalation.** Re-run any chunk that failed a verification with `model` set to your own tier and the failure appended to the prompt.

## 6. Report

Reply with this and nothing longer:

```
Comment review: <branch> vs <base>, <N> files, <M> comments in scope

Deleted   <n>   Shortened <n>   Moved <n>   Added <n>   Unchanged <n>

Per file (files with changes only):
  path/to/file.ts        -3 deleted, 1 shortened
  path/to/other.py       -1 deleted, 1 moved → path/to/impl.py

For the PR description:
  - <sentence removed from a comment, stating motivation or caller context>

Needs a decision:
  - <fact with no clear owner, one line, with the file it came from>
```

Omit empty sections. Do not commit. Tell the user the changes are in the working tree for review.

## Constraints

- Comments only. No renames, extractions, reformatting, or logic changes, even when the `code-comments` skill says the name or code needs fixing. Put those in "Needs a decision".
- No comment gains motivation, history, or compliance statements during the review. Added comments require a breakage sentence in the subagent report.
- Generated files, vendored code, migrations already applied, and third-party headers stay untouched.
- License headers stay untouched.
