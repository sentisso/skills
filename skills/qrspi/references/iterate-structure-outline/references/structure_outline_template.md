---
type: structure-outline
repos:
  - identifier: <Repository identifier>
    sha: <Commit SHA>
---

# <Implementation Outline Title>

<Two or three sentences describing the implementation approach.>

## Desired End State

<The result the completed change delivers.>

## Implementation Overview

- [ ] Phase 1: <Testable Result> (depends on: none)
- [ ] Phase 2: <Next Testable Result> (depends on: Phase 1)

## Phase 1: <Testable Result>

<What this phase accomplishes and why it comes first.>

**Depends on:** <Earlier phases whose code this phase needs, or none.>

### Signatures and Types

```<language>
<New and changed signatures and types without bodies: names, parameters, return types, and fields, each with one line of behavior.>
```

### Change Outline

<Show the relevant code shapes and ownership around the signatures above, without repeating them. Choose the views and order that explain this phase: file tree, contracts, tables, call trees, component trees, or pseudocode. Place short explanations beside each view. Include the tests supporting this result.>

### Validation

#### Automated Verification

- [ ] <Runnable command and what it verifies.>

#### Manual Verification

<Include checks requiring human judgment when applicable.>

## Phase 2: <Next Testable Result>

<Repeat the phase structure for the work needed.>

## Open Questions

<Unsettled scope or phase choices, or "None.">
