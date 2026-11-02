# Create a Pull Request

Open or update a pull request whose description lets a reviewer understand the change without the workflow documents.

Follow these steps in order.

## 1. Read the Documents and the Branch

Read the design documents, the plan or outline, and the original request in full. Find the base branch with `gh repo view --json defaultBranchRef -q .defaultBranchRef.name`, then run `git log --oneline <base>..HEAD` and `git diff --stat <base>...HEAD`. Read changed files as needed to describe them.

## 2. Check Readiness

Confirm that every phase is complete and the working tree is clean apart from the task directory. Otherwise, list what remains and ask whether to open a draft anyway.

Run the repository's full automated checks on the last commit and keep the actual results for the description. Report failures and ask before continuing.

## 3. Read the Description Template

Read `$SKILLBASE/references/create-pr/references/pr_description_template.md`. When the repository has a pull request template, follow it and fit these sections into it.

## 4. Write the Description

Write for a reviewer who reads only the description: they should know what changed, why, which decisions were made and set aside, and how to verify the change. Explain why in the summary, since the diff shows what changed.

Workflow documents stay local by default, so carry the reasoning in the description itself. Link the documents only when the repository commits them, and do not paste them.

Keep the title under 70 characters.

## 5. Confirm and Publish

Show the title and description, ask whether the pull request should be ready or draft, and wait, since publishing is visible to others.

Push with `git push -u origin <branch>`. When `gh pr view` finds a pull request for the branch, update it with `gh pr edit`. Otherwise, run `gh pr create --base <base>` with `--body-file`, adding `--draft` for a draft.

## 6. Read the Final-Answer Template and Respond

Read `$SKILLBASE/references/create-pr/references/pr_final_answer.md` and report the pull request.
