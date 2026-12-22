# Predictable function names

- Trigger: Function added or renamed, or what it does, returns or decides changed
- Requires: A function's name tells a reader at the call site what it does and returns, without opening its definition.

## Details

From the name alone, a reader can tell:

- Its main effect, including every state change the caller must account for.
- What it takes and returns, in which representation when several are plausible, and how it reports absence or failure.
- The policy its signature leaves open, such as a selection, order or threshold. Every criterion the name states is one the body applies.

A verb or prefix keeps its conventional meaning in the codebase and the standard library. A verb that fits any function fails, and so does a verb without an object the context does not supply. A name that reads as a value fits only accessors, conversions, math functions and functions passed to chained methods.

## Why

Reviewers and agents read call sites in a diff, without the definition. A name that hides an effect leads callers to handle it twice or not at all. Anything else it hides forces a lookup at every call site.

## Does not apply when

- A framework or an implemented interface fixes the name.

## Examples

### Bad

```ts
await processPayment(order)
await sendReceipt(order)
```

The reader cannot tell whether the card was charged or only authorized.

### Good

```ts
await capturePayment(order)
await sendReceipt(order)
```

### Bad

```ts
const expiresAt = toTimestamp(payload.expiresAt)
```

A timestamp can be seconds, milliseconds, a `Date` or an ISO string.

### Good

```ts
const expiresAtMs = dateStringToEpochMs(payload.expiresAt)
```

### Bad

```ts
private async publishToDlq(message: JsMsg, payload: TPayload): Promise<boolean>
```

It catches every error and returns `false`. A caller that expects a throw ignores the result.

### Good

```ts
private async tryPublishToDlq(message: JsMsg, payload: TPayload): Promise<boolean>
```

### Bad

```ts
const compareRules = (a: Rule, b: Rule): number => a.validTo.getTime() - b.validTo.getTime()
```

### Good

```ts
const byLatestValidTo = (a: Rule, b: Rule): number => b.validTo.getTime() - a.validTo.getTime()
```

The order is inverted so that `rules.sort(byLatestValidTo)` matches the name.

## How to fix

Rename and update every call site. When no single name fits, the function does more than one thing, so split it first. Keep observable behavior unchanged.

## Related rules

- Predictable value names: the same test for values.
