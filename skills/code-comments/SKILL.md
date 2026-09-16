---
name: code-comments
description: "Decides whether a code comment, docstring, JSDoc, TSDoc, JavaDoc or XML doc block exists and what it may contain. Use whenever you write or edit code, whenever you finish a feature that touched an interface, an implementation and config, whenever you add a TODO or a workaround, and whenever the user asks to clean up, strip, reduce or review comments. Any code edit is in scope, even when the user did not mention comments."
license: MIT
metadata:
    tags: "Code Comments, Documentation, Architecture, Code Quality"
    category: "engineering"
---

# code-comments

A comment is the one part of a file the compiler does not check. Every sentence in it is a claim the next reader has to trust, and a claim that becomes wrong the moment the code it describes moves. This skill keeps comments few, short, and owned by the artefact whose reader needs them.

The expected number of new comments for an ordinary code change is zero.

## Why agents over-comment

Four habits produce most comment noise. Recognise them in your own output before writing:

1. Paraphrasing the code. The comment says what the name and signature already say.
2. Leaking across layers. The interface explains the query. The entity explains the service. The config explains the reader.
3. Proving understanding. The comment records why the feature exists, what happens without it, which requirement it satisfies, or which alternatives you rejected. That is a message to the reviewer, and it rots the moment the change merges.
4. Writing the same fact three times. One feature touches an interface, an implementation and a config, and each gets a comment describing the whole feature.

## One fact, one owner

Every fact has exactly one artefact whose reader needs it to act. Before writing a comment, name the owner. If the owner is another file, another layer, or the PR description, write nothing here.

| Fact                                                                                           | Owner                                                         |
| ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| What a method promises: effect, guarantees (atomic, idempotent, ordered), errors, return value | The interface or public signature doc                         |
| How the promise is kept: query shape, algorithm, storage layout                                | The implementation, and only at the line a reader could break |
| Which values a setting accepts: units, range, default, observable effect                       | The config definition                                         |
| A constraint the caller must uphold                                                            | The call site, after a name or type has failed to express it  |
| Which code calls it, why the feature exists, what happens without it                           | The PR description                                            |
| Why the previous version was wrong                                                             | The commit message                                            |
| What a hard-to-get-right case guards against                                                   | The test name                                                 |

A mechanism that lives at the implementation may still need a comment there. Keep it when deleting the comment lets a reader refactor the mechanism into something that breaks the interface guarantee. The comment names the guarantee the mechanism protects, in one line, beside the line that protects it.

## Vocabulary test

A comment may use only words the file could import. Naming a constant, method, table, query or job from another layer inside a comment couples the files as strongly as an import would. For each identifier or concept in the comment, ask: could this file reference it in code without violating the architecture? If no, delete the sentence.

- An interface doc states what happens. It never states how, and never names a status constant, a table, a query or another layer's process.
- An entity states what it is. It never states which service or use case reads it.
- A config definition states what a value means. It never states which code reads it.
- A call site states what the caller guarantees. It never explains the internals of the callee.
- A mechanism that implementers must respect becomes a one-clause guarantee at the interface ("Atomic with respect to concurrent status changes"). The mechanism itself stays in the implementation.

## Replacement test

Apply to every sentence of an interface, port, abstract class, public type or exported API doc:

> Replace the implementation with an in-memory one, another database, or a remote service. Observable behaviour stays the same. Is this sentence still true?

A sentence that becomes false under a valid replacement describes the implementation. Remove it from the interface. If the fact protects a refactor, it moves to the implementation that owns it.

## When a comment exists

Default to none. Write one only when deleting it lets a careful future reader break the code without noticing. State the breakage in one sentence. No breakage sentence, no comment.

Qualifying, each worth one line:

- A constraint the code cannot express: ordering, a race, an external contract.
- A workaround for a named external constraint.
- A value that looks wrong and is right.

Disqualified:

- What the code does.
- What a parameter is, when the name says it.
- Why the feature exists, or what would happen without it.
- Which callers depend on it.
- That a requirement or instruction was met.
- What you considered and rejected.

When the breakage sentence is uncertain, leave the code uncommented.

The reply to the user and the PR description are where understanding goes. A comment is never that place.

## Workarounds

A workaround comment names the concrete external constraint that forces the code: the tool, the version, the behaviour. "Weird but necessary" and "workaround for a bug" fail the breakage test because they give the reader nothing to check.

```ts
// Node 20.11 resolves this symlink relative to the process cwd rather than the config file, so resolve it explicitly before passing it to esbuild.
```

Include an external issue identifier only when it tells the reader when the workaround can be removed. The comment states the constraint and stops. Investigation history stays out.

## TODO comments

A TODO names one concrete unfinished action that belongs in source code, and the condition blocking it when one exists.

```ts
// TODO: remove the compatibility branch after dropping PostgreSQL 14 support.
```

Disqualified: "TODO: improve this later", plans, task summaries, ideas, and anything the user or a tracker already holds.

## Size

A method doc is one sentence stating the effect, then one sentence or tag per contract fact. Contract facts: a precondition, a guarantee (atomic, idempotent, ordered), an error condition, an edge-case result, a complexity or blocking property. Each one passes the breakage test, the vocabulary test and the replacement test on its own. Length equals the count of contract facts, so a method with five guarantees gets five lines and a method with none gets one sentence.

Reasoning about why the contract is what it is stays out at every length. A paragraph is the signal to decompose: list the contract facts it contains, keep those, delete the rest.

An inline comment is one line. A second line describing mechanism means the name or the code needs fixing. Fix that instead.

When a linter or project rule requires a docstring on every public symbol, write the one-sentence effect and stop. The requirement licenses the sentence. It licenses nothing more.

## Phrases to delete on sight

- "Without this, ..." (motivation, PR description)
- "Implementations must ..." followed by a mechanism (rewrite as a one-clause guarantee)
- "This ensures / allows / handles / makes sure ..." (purpose tail)
- "Note that ...", "Important: ...", "Keep in mind ..."
- "@param x the x", "@returns the result" (restates the name)
- "Currently ...", "For now ...", "As of ...", "Previously ...", "We changed ...", "Was added because ..." (changelog narration)
- Any identifier from another file, layer or module

## Surrounding code

Match the surrounding code's naming and idiom. Match its comment density only downward: heavily commented surroundings do not license new comments.

## After a change

Before reporting the task done, list every comment you added or edited. Delete any that repeats a fact already present in a name, a signature, a type, a test name or another comment. Two comments stating the same guarantee or the same constraint are one fact written twice; keep the one at the owner from the table above.

When you drop a fact that still matters, say in the reply where it belongs and propose the move. Do not move it silently.

## When asked to clean up existing comments

1. List every comment in the target files.
2. For each, run the owner table, the vocabulary test, the replacement test and the breakage test.
3. Delete or shorten. Convert mechanisms at interfaces into one-clause guarantees. Move implementation facts from the interface to the implementation that owns them when they protect a refactor; otherwise delete.
4. Report in the reply: count deleted, count shortened, count moved, and any fact that needs a new owner.

## Example: repository interface

Before:

```ts
/**
 * Records that the confirmation email went out and purges the company
 * billing details in the very same write.
 *
 * Implementations must not split this into two writes: retries key off
 * `emailConfirmationSentAt IS NULL`, so a row whose billing details were
 * already dropped while the timestamp is still null would be retried
 * without the data needed to render the tax document.
 */
setEmailConfirmationSentAt(
    guid: ExtensionRequest['guid'],
    sentAt: Date,
): Promise<void>

/**
 * Drops the company billing details of every row that can no longer turn
 * them into a tax document — the payment status is one of
 * `UNFULFILLABLE_EXTENSION_REQUEST_PAYMENT_STATUSES`, or the row was
 * created before `purgeCreatedBefore`. Without this, details of a User who
 * never finished paying would be kept forever, as
 * `setEmailConfirmationSentAt` only ever reaches rows that made it to a
 * sent confirmation email.
 *
 * Implementations must do this in a single UPDATE: the job runs against a
 * live table, and read-then-write would race the confirmation email into
 * purging a row that has just earned its tax document.
 *
 * @returns how many rows lost their billing details.
 */
purgeStaleCompanyBillingDetails(purgeCreatedBefore: Date): Promise<number>
```

After:

```ts
/**
 * Records that the confirmation email went out and drops the company billing details in the same atomic write.
 */
setEmailConfirmationSentAt(
    guid: ExtensionRequest['guid'],
    sentAt: Date,
): Promise<void>

/**
 * Drops the company billing details of every row that can no longer turn them into a tax document.
 * Atomic: a row that becomes fulfillable during the call keeps its details.
 *
 * @returns how many rows lost their billing details.
 */
purgeStaleCompanyBillingDetails(purgeCreatedBefore: Date): Promise<number>
```

Deleted and where each fact went:

- The retry selection (`emailConfirmationSentAt IS NULL`) is the retry job's mechanism. It stays in the retry job. The interface keeps only the guarantee the job relies on: one atomic write.
- The status constant and the date rule are the query. They stay in the implementation, and only if the query is non-obvious there.
- "Without this ..." and the reference to the sibling method are motivation. PR description.
- "Single UPDATE" and "read-then-write" are the mechanism. Implementation. The interface keeps the guarantee in one clause.

The one line that moves to the implementation, beside the UPDATE:

```ts
// Keep the eligibility predicate in the UPDATE so a concurrent status change cannot purge a row that became fulfillable after a prior read.
```

Breakage sentence: splitting this into a SELECT and an UPDATE violates the atomicity the interface promises.

## Example: inline comment

Before:

```py
# Check if the user has admin rights before allowing deletion.
# This was added for the bulk-delete feature (see ticket PLAT-412)
# to ensure regular users cannot remove shared resources.
if not user.is_admin:
    raise PermissionError
```

After:

```py
if not user.is_admin:
    raise PermissionError
```

The name `is_admin` and the raised error say everything. The ticket and the feature belong in the PR description.

## Example: a comment that stays

```py
# Sorted before dedup: the vendor API returns duplicates with differing
# timestamps and keeps only the first of each id it receives.
records.sort(key=lambda r: r.timestamp)
records = dedup_by_id(records)
```

Breakage sentence: removing the sort makes the API keep an arbitrary duplicate. The comment names an external contract the code cannot express. One sentence, one line of context.
