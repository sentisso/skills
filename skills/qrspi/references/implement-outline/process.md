# Implement the Agreed Change

Implement from the plan or outline when one exists, or directly from the available research and design documents. Use `outline-implementer-agent` for the code changes.

Follow these steps in order.

## 1. Read the Documents and Progress

Read the selected task directory's frontmatter-bearing workflow documents in full. Read referenced screenshots, HTML mockups, and diagrams when they help the work. Inspect repository instructions, current changes, and the relevant source files.

Use this precedence for implementation choices: plan > outline > TDD > PRD > design discussion > research > original request. Follow the user's latest instructions when they change the agreed result.

With a plan, use its checked tasks and `✅` phase headings as the record of progress. With only an outline, use its completed phase headings and checked validation items. Resume the first incomplete phase. Without a plan or outline, use the available documents and implement the change in one run.

## 2. Prepare the Branch

Work on a task branch. When the checkout is on the default branch, create one named after the task directory before the first change.

Check `git status` and ask about uncommitted changes outside the task directory before starting, because each phase commits and worktrees start from the last commit.

## 3. Choose What Runs in Parallel

A phase is ready when every phase it depends on is complete. When several phases are ready and their plan **Files** lists share no file, run each in its own git worktree at the same time. Create each worktree from the current commit with `git worktree add -b <task-branch>-phase-<N> ../<repo-name>-worktrees/<task-branch>-phase-<N>`, unless repository instructions name another location.

Run these one at a time in the current checkout: phases with overlapping files, phases without a **Files** list, and every phase when no subagent tool is available.

Before the first parallel run, show the user the phases, worktree paths, branches, and merge order, and wait for approval.

## 4. Delegate Each Phase

Launch a new `outline-implementer-agent` for every phase, so each phase starts with a clean context. Do not reuse an implementer across phases. With a plan or outline, assign the next ready phase by default; run a requested group or all phases as one implementer per phase.

Keep the prompt short: absolute document paths, their precedence, the phase number, review timing, and the working directory. Use absolute paths because the documents stay in the main checkout's task directory and worktrees do not contain them.

For a parallel phase, also say that other implementers run in parallel, that it works only in its worktree, and that it leaves workflow documents unedited and reports its results instead.

For direct implementation, ask the implementer to complete the whole change from the supplied documents. When subagents are unavailable, use the fallback instructions in the main skill.

## 5. Merge Parallel Phases

Merge finished phase branches into the task branch one at a time in phase-number order. After each merge, run that phase's automated checks on the merged code and fix failures before the next merge. Record each reported task and check result in the plan or outline. Remove the merged worktree with `git worktree remove` and delete its branch with `git branch -d`.

When an implementer stopped on a mismatch, keep its worktree and present the mismatch.

## 6. Verify and Record Progress

Review each implementer's result and verification evidence. Fix failed checks before marking them passed. In the plan or outline, check automated validation items as they pass. Check manual items when the user confirms them, then check the phase's item in the overview or phase list and mark its heading with `✅` once all validation is confirmed.

Continue to the next phase once automated checks pass and no manual checks remain. Pause for pending manual checks by default. Follow a request to run a group or all phases continuously, verifying between phases and leaving unconfirmed manual checks pending for the final review.

If code and design differ in a way that changes the agreed result, present the mismatch and ask the user to settle the approach.

## 7. Report the Current Result

Summarize what changed, checks run, and any manual verification needed. For a phase pause, state the next phase and wait for the user's test results or request to continue.

When a workflow document was updated, offer to open it for review in VS Code, Cursor, or the user's preferred editor or browser.

Each phase lands as its own commit, which the pull request description lists. Put fixes after review in a follow-up commit whose message names the phase. Keep artifact progress in its existing document.

## 8. Continue the Requested Scope

For each next phase within the requested scope, launch a new implementer and verify the result. When several newly ready phases have no overlapping files, run them in parallel as in step 3. When all requested work is done, read `$SKILLBASE/references/implement-outline/references/implement_outline_final_answer.md` and use it to report completion or pending validation.
