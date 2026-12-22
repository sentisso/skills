# Stepdown function ordering

- Trigger: Function/method added, moved, removed, made public, or its same-file calls changed
- Requires: Within a file/class, every function appears above the functions it calls (a topological order of the call graph, callers first).

## Details

Entry points (exported or public functions, test cases) come first. Among functions with no ordering constraint between them, place each function's helpers directly below it, in order of first call (depth-first). A helper with several callers goes below the last of them. Mutually recursive functions count as one unit, ordered internally by when the entry point first reaches them. Top-level code that runs when the file loads goes at the bottom.

## Why

Readers scan a file from top to bottom. When callers come first, a reader sees the overview before the details and can stop once they know enough. Bottom-up order forces the reader to load helpers into memory before learning what they are for. This slows both review and later changes.

## Does not apply when

- The file is an existing file that follows another ordering convention. Reordering it adds noise to the diff and mixes moves with behavior changes.

## Examples

### Bad

```ts
function toCents(amount: number): number {
  return Math.round(amount * 100);
}

export function exportInvoice(invoice: Invoice): string {
  const total = toCents(invoice.total);
  return [...formatLines(invoice.lines), `Total: ${total}`].join("\n");
}

function formatLines(lines: Line[]): string[] {
  return lines.map((line) => `${line.name}: ${toCents(line.price)}`);
}
```

### Good

```ts
export function exportInvoice(invoice: Invoice): string {
  const total = toCents(invoice.total);
  return [...formatLines(invoice.lines), `Total: ${total}`].join("\n");
}

function formatLines(lines: Line[]): string[] {
  return lines.map((line) => `${line.name}: ${toCents(line.price)}`);
}

function toCents(amount: number): number {
  return Math.round(amount * 100);
}
```

`exportInvoice` calls `toCents` first, but `toCents` goes below `formatLines` because `formatLines` also calls it.

## How to spot it

- A helper added in the diff sits above the function that calls it.
- A function gains a call to a function defined earlier in the same file.
- A new file ends with its exported functions.

## How to fix

Move whole functions. Keep bodies, names, signatures and visibility unchanged. Move only functions added or changed in this change.
