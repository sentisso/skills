---
type: plan
repos:
  - identifier: <Repository identifier>
    sha: <Commit SHA>
---

# Plan: <Title>

<One or two sentences: the outline this plan expands and the result it delivers.>

## Phases

- [ ] Phase 1: <Testable Result> (depends on: none)
- [ ] Phase 2: <Next Testable Result> (depends on: Phase 1)

## Phase 1: <Testable Result>

**Depends on:** <Earlier phases, or none.>

**Files:** <Every file this phase changes, including lockfiles, generated files, and changelogs.>

### Tasks

- [ ] 1.1 <Smallest change with its own check>
  - Files: `<path>` (<create | modify | delete>)
  - Change: <Behavior, the outline's signatures, and existing code to follow as `path:line`.>
  - Tests: <Test cases with inputs and expected outputs.>
  - Verify: `<command>`
  - [ ] 1.1.1 <Ordered sub-step, only when the task needs one>
- [ ] 1.2 <Next task>

### Validation

#### Automated Verification

- [ ] `<command>`: <what it verifies>

#### Manual Verification

<Checks requiring human judgment, or "None.">

## Phase 2: <Next Testable Result>

<Repeat the phase structure.>
