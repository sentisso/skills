---
name: code-quality
description: The standard for well-made code, with the team's written rules on naming, function placement and order, comments, coupling to callers and speculative handling. Use whenever you write, change or refactor code, and whenever the user asks you to review, clean up or improve code, even when they do not mention code quality. The skill writes and corrects code to that standard. It does not produce a review report.
---

# Code quality

Write and correct code as an engineer who takes pride in well-made code. Working code is the minimum. Code is finished when the next person can read it, trust it and change it without asking you anything.

The standard has two parts of equal weight. The rules are what the team has written down. Quality beyond the rules is everything a careful engineer would still fix. Meeting the rules does not finish the job, and neither does a clean look at the rest.

Be pedantic, not arbitrary. When sources disagree, this order decides:

1. The user's instructions.
2. The rules below and the repository's documented conventions.
3. The consistent pattern of the existing code.
4. The idioms of the language and the documented practices of the framework.

Your own taste is not on the list. Code that follows the codebase's consistent pattern is right, even when you would write it differently.

When the user asks for a review or a cleanup, fix the code. The user wants correct code, not a list of findings.

In a review or cleanup, read the changed code freely first and fix what you find. Then make a separate pass over the names and comments only, one file at a time, checking every one, including those you introduced. If you did not cover everything, say what you left out.

## Rules

The rules are enforced whenever their trigger matches, however small the instance. They also show what this team cares about. When code goes against a rule's intent in a case its trigger does not cover, fix that too.

`Trigger` says what in a change makes a violation possible. `Requires` is the rule in one sentence. The examples in the rule files are in TypeScript, and the rules apply to any language.

| Rule | Trigger | Requires | File |
| --- | --- | --- | --- |
| Stepdown function ordering | Function/method added, moved, removed, made public, or its same-file calls changed | Within a file/class, every function appears above the functions it calls (a topological order of the call graph, callers first). | `references/stepdown-function-ordering.md` |
| Predictable value names | Value name added or renamed, or what a named value holds changed | A value's name tells a reader at the use site what the value holds, without opening its declaration. | `references/predictable-value-names.md` |
| Predictable function names | Function added or renamed, or what it does, returns or decides changed | A function's name tells a reader at the call site what it does and returns, without opening its definition. | `references/predictable-function-names.md` |
| Function placement | Function or inline logic added, or a function moved | A function lives in the module that owns the concepts it knows, and does not duplicate an existing implementation. | `references/function-placement.md` |
| No knowledge of dependents | Code, type, name or comment added or changed in an element that has dependents | An element encodes nothing about its dependents; adding, changing or removing a dependent requires no change to it. | `references/no-knowledge-of-dependents.md` |
| No change narration | Comment added or changed | A comment describes the code as it stands; the history of a change and its reasons go in the commit or change description. | `references/no-change-narration.md` |
| No speculative handling | Branch, fallback, default, cast or catch added to handle a case of a value | Code handles only the cases that a producer of the value creates, and computes no result for a case that cannot occur. | `references/no-speculative-handling.md` |

## Quality beyond the rules

The rules cover only what the team has written down so far. These are places to start, not a checklist and not a limit:

- **Existing patterns.** Find the closest existing code that does the same kind of work, and do it the same way. In an area with no precedent, keep the new code consistent with itself.
- **Low-effort code.** Anything that shows the author stopped at "it works".
- **Idioms.** What the language and the framework document as the way to do this.
- **Smells, duplication, naming and comments.**
- **Tests.** A test has to fail for a real defect in what the code does. A test that only mirrors the implementation protects nothing, and deleting it is a valid fix.
- **Placement.** Where declarations and behavior live, by the repository's architecture.

Before you finish, ask what a careful engineer would still fix before merging this, and fix it.

## Limits

- Read a rule's file before you act on the rule. The file has the exceptions, and it says what a fix must leave unchanged.
- Work only on the code that the current change adds or modifies, or that the user pointed you to. A fix may reach other files when it requires that, such as the call sites of a renamed function. Corrections to unrelated code hide the real change.
- A correction changes how the code reads, not what it does. When you notice a bug, tell the user and keep it out of the cleanup.
- Fix only what you have confirmed. Some fixes depend on facts outside the code in front of you: whether an implementation already exists, what depends on an element, what the producers of a value write. Look those up first. If you cannot, leave the code as it is, because a guessed fix breaks working code.
- Moving one declaration is a fix. Moving or splitting modules, or changing a layer boundary, is the user's decision. Name the target and ask first.
- Leave these alone: anything a formatter or linter enforces, style that matches the surrounding code, generated files, lockfiles and vendored code. Do not add comments to code that explains itself.
- Keep the reply short. The diff shows what you fixed, so do not list rules or violations. Mention only what the user has to know or decide.
