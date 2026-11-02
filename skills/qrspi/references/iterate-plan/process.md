# Iterate an Implementation Plan

Revise the tasks, files, and checks of an existing plan, or finish a partially written plan.

Follow these steps in order.

## 1. Read the Plan and Context

Read the selected plan, its outline, relevant workflow documents, and named files in full. Understand the agreed behavior, existing progress markers, and the user's feedback.

For a finished plan with no feedback, ask what the user wants to revise. For an unfinished plan, resume its remaining phases.

## 2. Verify the Affected Code and Commands

Check the feedback against source files and existing tests. Use the research agents for gaps and wait for their results. Confirm the repository's verification commands before changing verify commands or validation.

## 3. Read the Document Template

Read `$SKILLBASE/references/iterate-plan/references/plan_template.md`.

## 4. Rework the Tasks

Keep each task the smallest change with its own check, with its files, change, tests, and verify command. Cite existing code by `path:line` instead of pasting it.

Keep each phase's **Files** list complete, because implementation runs phases in parallel only when their file lists do not overlap.

Preserve valid completion markers for work already verified, and identify checks that need another run when tasks change.

When feedback changes phase order, scope, dependencies, or signatures, the change belongs to the outline. Update the outline first or ask the user, then carry the change into the plan.

## 5. Update the Plan in Place

Keep the existing path and metadata, updating the `repos` list as needed. Keep the phase list synchronized with the phase headings. Settle open questions with the user instead of recording them in the plan.

Treat plan feedback as a request to update the plan. A request to implement moves to the implementation process.

## 6. Read the Final-Answer Template and Respond

Read `$SKILLBASE/references/iterate-plan/references/plan_final_answer.md` and provide the updated file path and next command.

Offer to open the document for review in VS Code, Cursor, or the user's preferred editor or browser.
