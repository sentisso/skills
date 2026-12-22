# Function placement

- Trigger: Function or inline logic added, or a function moved
- Requires: A function lives in the module that owns the concepts it knows, and does not duplicate an existing implementation.

## Details

Two questions decide where a function lives:

1. Would a caller in another module use it unchanged? Domain-free helpers, such as a sleep or a string parser, and facts about one type, such as an order's total, usually would. A threshold, eligibility check or validation that one feature chose usually would not, even when it reads only one type's fields. Such a function stays in its feature's module.
2. If it would, which module? The lowest one that can see everything it uses: the shared utilities when it uses nothing the repository defines, even if it works on a dependency's types, otherwise the repository module that defines its types. It takes that module's usual form, such as a method or a sibling file. The repository's architecture decides which modules are lower.

No function or inline logic repeats what the standard library, a dependency or the repository provides.

## Why

Authors and agents add helpers to the file they are editing, because it is faster than searching. A function buried in an unrelated module is invisible to the next author, who writes another version. The copies drift on edge cases, and a fix reaches only one of them.

## Does not apply when

- The function's module is deployed or published on its own and must not depend on the lower module.
- The logic is a short composition of existing calls that reads clearly inline.

## Examples

### Bad

```ts
// src/billing/invoice.controller.ts
const isUserActive = (user: User): boolean => user.deactivatedAt === null && user.isEmailVerified
```

### Good

```ts
// src/users/user.rules.ts
export const isUserActive = (user: User): boolean => user.deactivatedAt === null && user.isEmailVerified
```

### Bad

```ts
// src/users/user.rules.ts
export const isEligibleForTrialExtension = (user: User): boolean => user.plan === 'trial' && user.loginCount >= 5
```

It reads only user fields, but the threshold is a decision of the trial feature.

### Good

```ts
// src/trials/trial-extension.service.ts
const isEligibleForTrialExtension = (user: User): boolean => user.plan === 'trial' && user.loginCount >= 5
```

## How to fix

1. Answer the two questions in Details.
2. When the function moves, search the target module, the standard library and the dependencies for an equivalent, and use it.
3. If none exists, move the function there.

Keep each caller's behavior, including on edge cases where an equivalent differs.
