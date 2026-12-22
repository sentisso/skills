# No change narration

- Trigger: Comment added or changed
- Requires: A comment describes the code as it stands; the history of a change and its reasons go in the commit or change description.

## Details

Every comment reads as true and complete to a reader who has never seen an earlier version of the code. A comment may explain why the code is written as it is, including why an alternative a reader would reach for fails.

## Why

A comment is read long after its change, by someone who does not know the earlier version. Narration only makes sense against that version, so the reader has to reconstruct it, and the text stays after it stops being news. It passes review because the reviewer is looking at the same diff the comment describes.

## Does not apply when

- The comment marks a temporary state with a removal condition, such as a workaround linked to its upstream issue.
- The element is itself a change record, such as a database migration.
- The comment states a versioned contract, such as a deprecation or `@since` tag.

## Examples

### Bad

```ts
// Instead of acking right away, we wait until the DLQ publish succeeds,
// and use ackAck so a lost ack no longer causes duplicates.
return message.ackAck()
```

### Good

```ts
// Remove from the source stream only once the message is safely on the DLQ. ackAck
// rather than ack: a lost ack is redelivered and publishes a duplicate to the DLQ.
return message.ackAck()
```

Both comments contrast with `ack`. The good one compares with an alternative a reader would consider, the bad one with the previous version.

### Bad

```ts
/** Finds a user by email. Changed to case-insensitive matching. */
export function findUserByEmail(email: string): Promise<User | undefined>
```

### Good

```ts
/** Finds a user by email, ignoring case. */
export function findUserByEmail(email: string): Promise<User | undefined>
```

## How to spot it

- Words that compare with an earlier version: "now", "new", "changed", "previously", "no longer", "updated", "fixed", "moved from".
- A pull request or ticket reference without a removal condition.
- A comment that makes sense only next to the removed lines.

## How to fix

Rewrite the comment as a statement about the current code and keep any reason that still holds. Delete it when no such reason remains. Put the history in the change description. Leave the code unchanged.

## Related rules

- No knowledge of dependents: comments about the element's dependents; this rule covers its past.
