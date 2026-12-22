# Predictable value names

- Trigger: Value name added or renamed, or what a named value holds changed
- Requires: A value's name tells a reader at the use site what the value holds, without opening its declaration.

## Details

A value is a variable, constant, parameter, field or property. From the name alone, a reader can tell:

- Its kind. A boolean is a predicate, a collection a plural noun, a map a plural noun with its key, a single value a singular noun.
- Its representation, when several are plausible: identifier or entity, position or element, unit, point in time or duration, raw or parsed.
- Which items it holds, when it holds a subset. Every item meets each criterion the name states.

A generic noun that fits any value fails. So does an abbreviation that is not an established term, and a name that states a relation without what it relates to.

## Why

Readers meet a value at its use site, often with the declaration outside the diff. An open name forces a lookup. A misleading name is worse, because the reader skips the lookup and acts on a wrong assumption.

## Does not apply when

- An external contract fixes the name, such as a database column or an API field.
- A callback parameter or loop variable lives for a few lines, and its collection's name gives its kind.
- The type makes a wrong representation a compile error, such as a branded identifier type.

## Examples

### Bad

```ts
const due = candidates.filter((unavailability) => isDue(unavailability, today))
```

### Good

```ts
const dueUnavailabilities = candidates.filter((unavailability) => isDue(unavailability, today))
```

### Bad

```ts
const last = entries.findLastIndex(isReminder)
const messagesSince = entries.slice(last + 1).filter(isMessage).length
```

### Good

```ts
const lastReminderIndex = entries.findLastIndex(isReminder)
const messagesSinceReminder = entries.slice(lastReminderIndex + 1).filter(isMessage).length
```

### Bad

```ts
const validOrders = orders.filter((order) => order.lines.length > 0)
```

The name claims full validation.

### Good

```ts
const nonEmptyOrders = orders.filter((order) => order.lines.length > 0)
```

## How to spot it

- A bare adjective, participle or generic noun as a name.
- A name that would fit two representations of its value, and a type that does not tell them apart.
- A comment at the declaration that completes the name.

## How to fix

Rename to state what the value holds. Keep types and behavior unchanged.

## Related rules

- Predictable function names: the same test for functions.
