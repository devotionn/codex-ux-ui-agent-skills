# Context loading

Codex should not load the entire design corpus for every UI task.

## Minimal loading matrix

- component work → component skill + component rules + relevant tokens + framework adapter
- screen work → screen skill + taste direction + tokens + relevant component specs + framework adapter
- accessibility audit → accessibility skill + accessibility references + verification rules
- redesign → redesign skill + existing project conventions + taste + relevant component/token rules
- ship → ship skill + verification rules + project test/gate commands

Load named design-system references only when selecting, matching, or auditing a visual direction. Load framework adapters only for the stack being changed.

When a task spans multiple skills, compose the smallest set necessary rather than loading the full repository.

## UX behavior diagnosis

For a concrete interaction symptom, run `python scripts/ux.py search "<symptom>" --k 4` in this repository. Read only returned records and relevant existing rules. Retrieval scores are lexical, not confidence; review applicability, ambiguity and source status. If no hit, inspect the product and ask for relevant constraints rather than loading all 70 entries. Validate the actual implementation and record unavailable checks.

For web behavior tasks, run `python scripts/ux.py resolve "<symptom>" --platform web` to inspect candidate Pattern checks and scope. Use explicit `--id UX-...` for reviewed concepts; no matching Pattern is valid. Never infer correctness from lookup alone; execute relevant tests and report evidence.
