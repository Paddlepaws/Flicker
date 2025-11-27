Flick-ermine JSON Editing Conventions

Purpose
- This document defines editing conventions for `Flick-ermine (v0.3x).json` to keep it consistent and machine-friendly.
- Agents and humans should follow these rules when adding, changing, or removing fields.

Top-level guidance
- Do not remove the `_instructions` field at the top of the file. It serves as the in-file guide and should be kept updated.
- The JSON must remain valid: no comments, all keys and strings quoted, and use proper arrays and objects.

Naming conventions
- Use `snake_case` for keys (e.g., `behavioral_probability_scores`).
- Use lowercase condition keys inside `conditions` (e.g., `dangerous`, `after_close_calls`). Prefer descriptive names.

Behavioral probability shape
- All behavioral probability entries live under `extra_fun_fields.behavioral_probability_scores` and must follow this shape:

  "behavior_key": {
    "baseline": <number>,
    "conditions": { "condition_key": <number>, ... },
    "notes": "human-friendly explanation"
  }

- `baseline` and condition values are numeric on the same scale as `scale_max` (default 1000). Higher = more likely.
- Include a `scale_max` at the top of `behavioral_probability_scores` to define the numeric range.

Condition keys and usage
- Condition keys are arbitrary labels representing context (e.g., `dangerous`, `treasure_stressed`, `after_close_calls`).
- Use the same condition key consistently across behaviors to enable straightforward lookups.
- When adding a new condition, add it to any relevant behaviors under `conditions` with a numeric override.

Adding behaviors
- Pick a clear `behavior_key` in `snake_case`.
- Provide a reasonable numeric `baseline` and any `conditions` needed.
- Add a brief `notes` string explaining when/why the condition overrides baseline.

Examples
- Add a new behavior example:

  "extra_fun_fields": {
    "behavioral_probability_scores": {
      "scale_max": 1000,
      "check_harness_security": {
        "baseline": 100,
        "conditions": { "prelaunch": 900, "during_repairs": 400 },
        "notes": "How likely she is to check harness security under different contexts."
      }
    }
  }

Editing guidelines
- Keep numeric values as integers where possible.
- Don't place executable code or comments in the JSON; use the `_instructions` top-level field or this README for notes.
- Prefer adding small, incremental changes rather than wide structural changes to avoid merge conflicts.

Testing and validation
- After edits, validate JSON syntax with a JSON linter or `python -c "import json,sys; json.load(open('path'))"`.
- Use `tools/compute_probabilities.py` to run a quick smoke-check by invoking it with the conditions you expect.

Versioning and notes
- If you make changes that alter semantics (e.g., change combination algorithm), bump the `version` field and add an entry to `version_notes` describing the change.

If you need to support richer condition logic
- Consider adding optional fields to behaviors like `weights` or `strategy`:
  - `strategy`: "max" (default) | "add" | "multiply"
  - `weights`: { "baseline": 1.0, "condition_key": 0.5, ... }
- If you add these fields, update `tools/compute_probabilities.py` to interpret them.

Contact
- If you're unsure about a structural change, add a suggested change as a draft copy (e.g., `behavioral_probability_scores.draft`) and ask a maintainer to review.
