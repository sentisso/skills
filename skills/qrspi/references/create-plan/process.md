# Create an Implementation Plan

Expand the agreed outline into ordered tasks that an implementer can complete in a fresh context without further questions.

Follow these steps in order.

## 1. Read the Outline and Design Documents

Read the outline, the design documents (design discussion, PRD, TDD), and the original request in full in the main context. Read the research as needed for source paths.

A plan expands an outline. When no outline exists, offer to create one first.

Carry the outline's phase order, dependencies, and scope into the plan unchanged.

## 2. Read the Cited Code and Commands

Read the source files the outline cites. Confirm paths, line numbers, signatures, and the repository's test and verification commands. Use the research agents for remaining gaps and wait for their results.

## 3. Read the Document Template

Read `$SKILLBASE/references/create-plan/references/plan_template.md`.

## 4. Break Each Phase into Tasks

Turn each outline phase into one top-level branch of the task tree, which one implementer completes in a fresh context. Make tasks the smallest changes that have their own check, in the order they must be made. Add subtasks only when a task needs ordered steps that share one check.

For each task, give the files to create, modify, or delete; the change, with its behavior, the outline's signatures, and existing code to follow as `path:line`; test cases with inputs and expected outputs; and the verify command.

Cite existing code by `path:line` instead of pasting it. Write new code only for signatures and where the exact shape is the decision. Keep to the changes the outline and design describe, and leave refactoring and cleanup of nearby code out.

List every file each phase changes under **Files**, including lockfiles, generated files, and changelogs, because implementation runs phases in parallel only when their file lists do not overlap. Carry each phase's automated and manual validation from the outline, using the repository's actual commands.

## 5. Check That the Plan Is Self-Contained

An implementer reading only the plan and the sources it cites should complete each phase without asking questions. Settle open questions with the user before writing the answers in; the plan has no Open Questions section.

When the outline cannot be followed, such as a wrong assumption or a missing phase, stop and propose the outline change instead of planning around it.

## 6. Write the Plan

Write `NN-plan-<description>.md` in the selected task directory using the next available number. Include the relevant `repos` identifiers and SHAs, or `repos: []`.

## 7. Apply Plan Feedback

Ask the user to spot-check the plan, since the design and outline are already agreed. Verify any factual corrections, then revise the plan in place.

## 8. Read the Final-Answer Template and Respond

Read `$SKILLBASE/references/create-plan/references/plan_final_answer.md` and provide the document path and implementation command.

Offer to open the document for review in VS Code, Cursor, or the user's preferred editor or browser.
