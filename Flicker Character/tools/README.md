Compute Probabilities Helper — README

Purpose
- Small helper to compute effective behavioral probability scores from the Flicker JSON at `Resources/Flick-ermine (v0.3x).json`.
- Intended for humans and for LLM agents that need to consult the JSON and apply simple rules to decide which behaviors are likely.

Quick requirements
- Python 3.8+ installed and on PATH.
- Run from project root (the default JSON path is `Resources/Flick-ermine (v0.3x).json`).

CLI usage (PowerShell examples)

# Compute all behaviors given active conditions `dangerous` and `after_close_calls`
python tools\compute_probabilities.py --json "Resources\Flick-ermine (v0.3x).json" --conditions dangerous,after_close_calls --pretty

# Compute a single behavior's effective values
python tools\compute_probabilities.py --conditions danger --behavior interrupt_treasure_mid_sentence --pretty

What the script returns
- JSON object with keys:
  - `scale_max`: numeric scale maximum (default 1000)
  - `active_conditions`: list of the active condition keys provided
  - `behaviors`: object mapping behavior_key -> details
    - each behavior detail contains: `baseline`, `conditions` (map), `notes`, `score` (effective numeric), `normalized` (score/scale_max), `matched_conditions` (array)

Example output (abridged)
{
  "scale_max": 1000,
  "active_conditions": ["dangerous"],
  "behaviors": {
    "interrupt_treasure_mid_sentence": {
      "baseline": 150,
      "conditions": {"dangerous": 800, "genuine_vulnerable": 50},
      "notes": "Higher = more likely.",
      "score": 800,
      "normalized": 0.8,
      "matched_conditions": ["dangerous"]
    }
  }
}

Using this script as a tool for an LLM agent
- Simplest integration: expose this script as a callable tool that runs the Python process and returns its JSON output.
  - Example command to register as a tool (conceptual):
    - `python tools/compute_probabilities.py --json "Resources/Flick-ermine (v0.3x).json" --conditions {conditions} --behavior {behavior_key} --pretty`
  - The tool should capture the script stdout (JSON) and parse it to make decisions.

- Direct import (preferred for Python-enabled agents): import functions from `tools/compute_probabilities.py`
  - Example usage: 
    ```py
    from tools.compute_probabilities import load_json, compute_all
    data = load_json("Resources/Flick-ermine (v0.3x).json")
    results = compute_all(data, ["dangerous","after_close_calls"])
    ```
  - Returns the Python dict shaped as the CLI JSON output.

Behavior resolution algorithm
- Default strategy: effective score = max(baseline, any matching condition override).
- Normalized probability = score / scale_max.
- This rule is simple and deterministic; if you want additive or weighted strategies I'll add `--strategy` and additional schema fields.

Exit codes
- 0: success
- 2: JSON load error
- 3: requested behavior not found

Next steps you might want
- Add `--strategy` to support additive/weighted combination.
- Add a small wrapper to only return behaviors above an adjustable threshold.
- Provide the script as an HTTP microservice for remote LLM tool calls.

Support
- File location: `tools/compute_probabilities.py`
- For changes to the algorithm or schema, update both the script and `Resources/README_json_conventions.md` (see that file for JSON editing rules).
