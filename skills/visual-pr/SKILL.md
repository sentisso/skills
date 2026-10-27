---
name: visual-pr
description: Only use when the user explicitly invokes this skill by name.
---

# Describe a Pull Request

Create or update the Azure DevOps pull request for the current task with a concise description that helps a reviewer understand why the change exists and the shape of the implementation.

## Workflow

1. Read the description template:

    `${READ_TOOL_NAME}(visual-pr/references/pr_description_template.md)`

2. Identify or create the pull request:
    - Derive the organization, project and repository from `git remote get-url origin`. Both remote forms carry them: `git@ssh.dev.azure.com:v3/{org}/{project}/{repo}` and `https://{org}@dev.azure.com/{org}/{project}/_git/{repo}`. URL-decode the project name.
    - Look for an active PR from the current branch with the ADO MCP tool `ado_repo_pull_request`, using `action: "list"`, `project`, `repositoryId: {repo}`, `sourceRefName: "refs/heads/{branch}"` and `status: "Active"`.
    - If no PR exists, inspect `git status --short --branch` and the commits on the current branch.
    - Commit task-related changes when needed, push the branch with an upstream, and create the PR with `ado_repo_pull_request_write` (`action: "create"`, `sourceRefName`, `targetRefName`, `title`). Pass the ticket IDs in `workItems` (space-separated) so the PR is linked. Follow the repository's git safety protocol.
    - Ask the user to select a PR only when the current branch has no relevant work and there is no safe current-branch PR to create.

3. Gather the missing context needed to explain the change (you can skip items that are already in your context, avoid re-fetching content that you've already read):
    - Read the ticket with `ado_wit_work_item` (`action: "get"`, `expand: "All"`), plus its parent and any relevant task artifacts.
    - Read the complete PR diff (`git diff {target}...HEAD`) and enough surrounding code to understand behavior and ownership.
    - Collect PR metadata, changed files and linked work items with `ado_repo_pull_request` (`action: "get"`, `includeChangedFiles: true`, `includeWorkItemRefs: true`).
    - Read the `/show-me` skill for the visual-outline conventions used in the PR body.

4. Write the PR description using the template:
    - Keep **Why the change** to exactly one sentence.
    - Keep **Special things to note** to 1-3 bullets. Prioritize reviewer warnings, migrations, compatibility constraints, deliberate omissions, or surprising decisions. Write `- None.` when there are no special considerations.
    - Make **Change outline** a compact, `/show-me`-inspired structural view rather than prose or a file-by-file changelog.
    - Include only the views that help explain this PR:
        - SQL table and endpoint contract changes, plus pseudocode for business logic.
        - key data structure / type changes
        - A shallow file tree showing changed responsibilities.
        - React component tree changes, including important hooks, state, and package boundaries.
        - Call-tree, call-stack, control-flow, or data-flow changes.
    - Prefer `diff` blocks when showing changes to an existing shape. Show the complete target shape when most of it is new or diff notation would obscure ownership or order.
    - Keep each view focused on what a reviewer needs. Omit categories that did not change.
    - Keep the whole body under 4,000 characters, the Azure DevOps limit. Trim views before trimming **Why the change** or **Special things to note**.
    - Optional: if you know a work item ID/URL (`https://dev.azure.com/{org}/{project}/_workitems/edit/{id}`), a HumanLayer task URL, related plan/document URLs, or other relevant links, include them in the header. Otherwise omit the header.

5. Save and publish the description:
    - Use `.humanlayer/tasks/{task-slug}/pr-description.md` when the task directory exists; otherwise use `.humanlayer/tasks/pr-{id}/description.md`.
    - Update the PR with `ado_repo_pull_request_write` (`action: "update"`, `pullRequestId`, `repositoryId`, `project`, `description`: the saved file's contents).
    - Confirm the update succeeded: fetch the PR again with `ado_repo_pull_request` (`action: "get"`) and check that its description matches the saved file.

6. Report completion:
    - Do not end the run before the PR exists, is linked to its work items, and carries the published description.
    - Read `visual-pr/references/describe_pr_final_answer.md`.
    - Respond using that final answer template with the PR URL (`https://dev.azure.com/{org}/{project}/_git/{repo}/pullrequest/{id}`), the saved description path, and a concise list of changed files.

Always read and follow `visual-pr/references/pr_description_template.md`. Do not expand the PR body beyond that template.

Write as one human talking to another: avoid jargon and slang, and use simple, coherent, concise language.