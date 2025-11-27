"""Helper: compute effective behavioral probabilities from Flicker JSON.

Usage examples (PowerShell):
  python tools\compute_probabilities.py --json "Resources\Flick-ermine (v0.3x).json" --conditions dangerous,after_close_calls
  python tools\compute_probabilities.py --json "Resources\Flick-ermine (v0.3x).json" --conditions danger --behavior interrupt_treasure_mid_sentence

Behavior resolution algorithm:
  - Start with `baseline` (number).
  - For each active condition, if the behavior lists a numeric override in `conditions`, that value is considered.
  - The effective score is the maximum of baseline and any matching condition overrides (simple and predictable).
  - The script also returns a normalized probability (score / scale_max).

The top-level `_instructions` field in the JSON describes the shape used for behaviors.
"""

from __future__ import annotations
import json
import argparse
import os
from typing import Dict, Any, Iterable, Set


def load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def effective_score_for_behavior(behavior_obj: Dict[str, Any], active_conditions: Set[str], scale_max: int) -> Dict[str, Any]:
    """Compute effective numeric score for a single behavior object.

    behavior_obj expected shape: {"baseline": int, "conditions": {<k>: int, ...}, "notes": str}
    active_conditions: set of condition keys to consider.

    Returns a dict with: score (int), normalized (float 0..1), matched_conditions (list).
    """
    baseline = int(behavior_obj.get("baseline", 0))
    conditions: Dict[str, int] = behavior_obj.get("conditions", {}) or {}

    matched = [int(conditions[c]) for c in active_conditions if c in conditions]
    if matched:
        score = max([baseline] + matched)
    else:
        score = baseline

    normalized = float(score) / float(scale_max) if scale_max else 0.0

    return {
        "score": score,
        "normalized": normalized,
        "matched_conditions": sorted(list(set(conditions.keys()) & set(active_conditions)))
    }


def compute_all(json_data: Dict[str, Any], active_conditions: Iterable[str]) -> Dict[str, Any]:
    active_set = set(active_conditions)

    bmap = json_data.get("extra_fun_fields", {}).get("behavioral_probability_scores", {})
    # scale_max may be at the top of the map
    scale_max = int(bmap.get("scale_max", 1000))

    results: Dict[str, Any] = {"scale_max": scale_max, "active_conditions": sorted(list(active_set)), "behaviors": {}}

    for key, val in bmap.items():
        if key == "scale_max":
            continue
        if not isinstance(val, dict):
            # ignore malformed entries
            continue
        eff = effective_score_for_behavior(val, active_set, scale_max)
        results["behaviors"][key] = {
            "baseline": val.get("baseline", 0),
            "conditions": val.get("conditions", {}),
            "notes": val.get("notes", ""),
            **eff
        }

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute effective behavioral probabilities from Flicker JSON")
    parser.add_argument("--json", required=False, default=os.path.join("Resources", "Flick-ermine (v0.3x).json"), help="Path to the Flicker JSON file (relative to project root or absolute).")
    parser.add_argument("--conditions", required=False, default="", help="Comma-separated active condition keys, e.g. 'dangerous,after_close_calls'")
    parser.add_argument("--behavior", required=False, default="", help="Optional: limit output to a single behavior key")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")

    args = parser.parse_args()

    json_path = args.json
    active = [c.strip() for c in args.conditions.split(",") if c.strip()]

    try:
        data = load_json(json_path)
    except Exception as e:
        print(f"Error loading JSON '{json_path}': {e}")
        raise SystemExit(2)

    results = compute_all(data, active)

    if args.behavior:
        out = results["behaviors"].get(args.behavior)
        if out is None:
            print(f"Behavior '{args.behavior}' not found in JSON.")
            raise SystemExit(3)
        if args.pretty:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            print(json.dumps(out, ensure_ascii=False))
    else:
        if args.pretty:
            print(json.dumps(results, indent=2, ensure_ascii=False))
        else:
            print(json.dumps(results, ensure_ascii=False))


if __name__ == "__main__":
    main()
