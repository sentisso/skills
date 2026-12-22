# No knowledge of dependents

- Trigger: Code, type, name or comment added or changed in an element that has dependents
- Requires: An element encodes nothing about its dependents; adding, changing or removing a dependent requires no change to it.

## Details

The element's comments, types, parameters, branches and names state only its own contract: meaning, valid values and invariants. They stay true for any set of dependents, including the values dependents pass and why they choose them.

## Why

When an element encodes its dependents, each new or changed dependent edits it, which widens the change and makes reviewers check the other dependents. Comments about dependents go stale silently, because nothing in the dependent points to them.

## Does not apply when

- The element names something it depends on.
- The element is a composition root or a registry whose purpose is to list its members.

## Examples

### Bad

```ts
type ExpirationOptions = {
    /** The webhook that delivers the expiration result is only registered for CZ. */
    shouldAwaitResult: boolean
    timeoutMs: number
}
```

The DI container sets the value per country and gives the reason there. When the container changes, this doc goes stale.

### Good

```ts
type ExpirationOptions = {
    /** Whether the service waits for the expiration result before it returns. */
    shouldAwaitResult: boolean
    timeoutMs: number
}
```

### Bad

```ts
private runEachCollectingFailures = async <T extends { id: number }>(
    items: T[],
    idLogKey: 'pickupPointId' | 'unavailabilityId',
```

A new caller must edit this helper first.

### Good

```ts
private runEachCollectingFailures = async <T extends { id: number }>(
    items: T[],
    idLogKey: LogContextKey,
```

The logging module owns `LogContextKey`. Plain `string` lets a typo split log queries.

## How to fix

- Restate a comment as the element's own contract. Move the reason for a value to the code that chooses it.
- Replace a type that enumerates callers' values with the concept's type from its owning module.
- Replace a caller-specific branch with data the caller passes.
- Move knowledge that spans several dependents into the owning layer's documentation.

Keep observable behavior unchanged for existing callers.

## Related rules

- No change narration: comments about the element's past; this rule covers its dependents.
