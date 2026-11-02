# Create a Design Discussion

Use the research and the user's request to discuss what should change and how the pieces will fit together. Keep design choices with the user.

Follow these steps in order.

## 1. Read the Context

Read the selected task directory's workflow documents and the user's named files in full in the main conversation. Use the completed research to understand current behavior and the request to understand the desired result. Read supporting mockups and diagrams as needed.

Carry settled choices forward from the user's latest instructions and later design documents. Use live code to verify current behavior. If the desired change is missing, ask what result the user wants before drafting the design.

## 2. Fill Research Gaps

When a choice depends on facts that the research has not established, use `codebase-locator`, `codebase-analyzer`, or `codebase-pattern-finder` to investigate. Use `web-search-researcher` for relevant external sources. Wait for the findings and verify the relevant code before presenting options. Fold new facts into the research document when one exists.

## 3. Agree on Patterns and Decisions Before Writing

Before writing any document, present two lists in the conversation:

- The existing patterns the change should follow and those it should avoid, such as code the project is moving away from. Give each a `path:line` from the research or verified code.
- The open design decisions, one line each, ordered by how much each affects the others.

Ask the user to correct the patterns and add or drop decisions, then wait for their answer. Settling these first lets the user redirect the design before it is written up as a persuasive narrative.

## 4. Work Through the Decisions

Run the interview in the main conversation. Present one decision at a time with its options, tradeoffs, and a recommendation grounded in the codebase, then wait for the user's answer. Respond to clarifying questions until the choice is settled, then present the next decision.

Keep settled choices in the conversation, with their rationale and the alternatives set aside, until the document is written.

When the user asks for an early handoff, or before the context is compacted mid-interview, write the document now using steps 5 and 6. Record settled choices under **Resolved Design Questions** and the rest under **Design Questions**, so the decisions survive the break.

For visual choices, save a focused HTML mockup or diagram beside the document and provide an ordinary local link. Match the project's visual conventions and use real labels.

## 5. Read the Templates and Visual Guidance

Read `$SKILLBASE/references/create-design-discussion/references/design_discussion_template.md` and `$SKILLBASE/references/show-me.md`.

Use focused before-and-after diagrams, trees, contracts, or pseudocode to explain the current system, proposed result, and choices. Place each view beside the short explanation it supports.

Use `diff` blocks when the main point is what changes. Show the complete target shape when it makes ownership or order clearer.

## 6. Write the Discussion

Write `NN-design-discussion-<description>.md` in the task directory using the next available number. Fill its `repos` entries with the relevant repository identifiers and SHAs, or use `repos: []`.

Describe the current experience, desired result, scope, proposed architecture, and existing patterns to follow and to avoid. Include file locations and short examples of those patterns, along with the existing testing approach.

Describe the current and desired experience in terms of what users see and can do. Use the architecture and patterns sections for code structure, source references, and implementation examples.

Record each settled choice under **Resolved Design Questions** with the chosen approach, rationale, and why the alternatives were set aside. Keep only choices still open under **Design Questions**, each with options, tradeoffs, and a recommendation.

Use section headers that state the main point so the reader can understand the proposed change by skimming them.

Keep the document under about 200 lines, since it steers the outline. Leave file-by-file detail to the outline and plan, and link larger mockups and diagrams saved beside the document.

## 7. Review the Whole Document

Ask the user to review the whole document. Apply their feedback in place, keeping the prose and diagrams in step with each decision.

Offer to open the document for review in VS Code, Cursor, or the user's preferred editor or browser.

## 8. Read the Appropriate Final-Answer Template

When the document is saved with choices still open, read `$SKILLBASE/references/create-design-discussion/references/design_discussion_final_answer.md` and fill it with the document path and next question. After a requested early handoff, follow the requested step.

Otherwise, read `$SKILLBASE/references/create-design-discussion/references/design_discussion_final_answer_resolved.md`. Use `$SKILLBASE/references/workflow.md` for the next command. Offer an outline or direct implementation.
