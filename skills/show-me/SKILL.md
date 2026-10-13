---
name: show-me
description: Help the user understand the current topic visually with concise diagrams, code-shape sketches, or focused HTML artifacts.
disable-model-invocation: true
---

Help the user understand the current topic of conversation visually. Skip the preamble and keep prose brief. Pick the smallest view that makes the key point clear.

- Show logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

- Show conditional logic with three or more inputs as a decision table. Include every combination that matters, and mark rows the code does not handle:

```text
| cached | dirty | online | action                   |
|--------|-------|--------|--------------------------|
| yes    | no    | any    | return cache             |
| yes    | yes   | yes    | write, refresh cache     |
| yes    | yes   | no     | queue write              |
| no     | any   | no     | error  ← unhandled today |
```

- Show runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- Show UI structure as a component tree, including state and module boundaries that matter:

```tsx
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- Show file responsibility or a broad refactor as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

- Show messages between components over time with a Mermaid sequence diagram:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

- Show branching control flow or data flow with a Mermaid flowchart:

```mermaid
flowchart TD
    A[save requested] --> B{content changed?}
    B -- no --> C[return cached result]
    B -- yes --> D[write new content]
    D --> E[invalidate cache]
    E --> F[return fresh result]
```

- Show lifecycles, status enums, and connection or job states with a Mermaid state diagram. Label each transition with its trigger or guard:

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running: worker picks up
    running --> succeeded
    running --> failed
    failed --> queued: retry < 3
    failed --> [*]: retry = 3
```

- Show import structure, layering, cycles, or the reach of a change with a Mermaid dependency graph. Draw allowed dependencies as solid arrows and violations or cycles as dashed, labeled arrows:

```mermaid
flowchart LR
    ui[ui/] --> sessions[sessions/]
    sessions --> transport[transport/]
    transport -.->|cycle| sessions
```

- Use `diff` when the point is what changes and the surrounding shape already exists. Match the diff shape to the topic.

For a component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

For a file-layout change:

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # expands the slash command
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

For a call-tree or call-stack change:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

For a state or control-flow change:

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

- Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target shape:

```ts
function expandSkill(command: string): string {
    const skillName = command.slice(1);
    return `use the ${skillName} skill`;
}
```

- For a visual UI, layout, state comparison, or concept too dense for Mermaid, write one focused HTML file: a diagram, an infographic, or a short slide deck, whichever fits the point. Match the product's colors, type, spacing, and components; use real labels and data; support desktop and mobile. Then open it for the user with the command for their operating system:

```
# Linux
Bash(xdg-open path/to/show-me-{description}.html)

# macOS
Bash(open path/to/show-me-{description}.html)
```

Detect the operating system from the environment (for example `uname -s`) before choosing the command. If the command fails, print the file path so the user can open it.

### choosing a view

| the question                                 | view                   |
| -------------------------------------------- | ---------------------- |
| what does this logic do                      | pseudocode             |
| which inputs lead to which outcome           | decision table         |
| what calls what, in what order               | call tree              |
| how is the UI composed                       | component tree         |
| which file owns what                         | file tree              |
| who sends what to whom over time             | sequence diagram       |
| where does control or data branch            | flowchart              |
| what states can this be in                   | state diagram          |
| what depends on what, what breaks if X moves | dependency graph       |
| what changes                                 | diff in the same shape |
| what does it look like                       | HTML file              |

### guidance

Place each visual next to the short text it supports. Keep only the calls, files, props, states, and boundaries needed to answer the user's current question or the options to resolve the current discussion point.

You may use one of these, you may use several, it is unlikely you will use all of them. Use your judgement and don't overwhelm the user.
