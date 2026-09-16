# Subagent prompt for one chunk

Pass this as the `prompt` of an `Agent` call with `subagent_type: "comment-reviewer"`. The agent type carries the rules, the model and the report format; the prompt carries only what varies per chunk.

```
Review the comments in these files, changed on this branch relative to `{{BASE_REF}}`:

{{FILE_LIST}}

Diff for context: `git diff --numstat --diff-filter=d {{BASE_REF}}...HEAD -- <file>`
{{WHOLE_FILE_OR_EMPTY}}
```

`{{WHOLE_FILE_OR_EMPTY}}` is the single line `WHOLE_FILE` when the user asked for a whole-file review, otherwise empty.

Example call:

```
Agent({
  subagent_type: "comment-reviewer",
  description: "Review comments src/billing",
  run_in_background: true,
  prompt: "Review the comments in these files, changed on this branch relative to `origin/master`:\n\nsrc/billing/PurgeRepo.ts\nsrc/billing/PurgeJob.ts\n\nDiff for context: `git diff origin/master...HEAD -- <file>`"
})
```
