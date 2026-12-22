# No speculative handling

- Trigger: Branch, fallback, default, cast or catch added to handle a case of a value
- Requires: Code handles only the cases that a producer of the value creates, and computes no result for a case that cannot occur.

## Details

A case is a shape, a value, an absence or an error. Every branch, fallback, default, cast and catch handles a case that some producer of the value creates. Where the type allows a case that no producer creates, the code narrows the type, or excludes the case with a guard or an error.

## Why

A branch for a case that never arrives looks like a requirement, so every reader has to understand it. No input reaches it, so no test or production run shows whether it is right. A fallback also turns a producer's bug into a wrong result that nobody notices.

## Does not apply when

- The value crosses a boundary the codebase does not control, such as user input, an external service or a published API's callers.
- Stored data or queued messages written by an earlier version still hold the case.

## Examples

### Bad

```ts
const text =
    typeof entry.content === 'string'
        ? entry.content
        : Array.isArray(entry.content)
          ? entry.content.map((part) => (part as { text?: string }).text ?? '').join('\n')
          : ''
return text.startsWith(REMINDER_OPENING_TAG)
```

The only producer writes one string.

### Good

```ts
return typeof entry.content === 'string' && entry.content.startsWith(REMINDER_OPENING_TAG)
```

The guard stays, because the shared type also allows an array.

### Bad

```ts
const total = (order.lines ?? []).reduce((sum, line) => sum + (line.price ?? 0), 0)
```

### Good

```ts
const total = order.lines.reduce((sum, line) => sum + line.price, 0)
```

`lines` and `price` are required in the type, so an incomplete order fails where it is built.

## How to spot it

- A fallback or default on a value that its producers always set.
- A cast inside a branch, which shows the author guessed the shape.
- A new branch or catch that no test reaches.

## How to fix

1. Find the producers of the value and read what they write.
2. Remove the handling for every case that none of them creates.
3. Narrow the type where the value enters. When another owner's type still allows the case, exclude it with a guard or an error.

Keep the behavior for the cases that occur.

## Related rules

- No knowledge of dependents: for a case that only callers could pass, narrow the signature instead of relying on current callers.
