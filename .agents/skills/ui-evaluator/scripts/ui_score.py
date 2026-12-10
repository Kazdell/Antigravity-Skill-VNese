#!/usr/bin/env python3
"""Deterministic anti-inflation UI visual evaluator calculator (zero external deps)."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Dict, List, Optional, Tuple

WEIGHTS: Dict[str, Tuple[str, float]] = {
    "D1": ("First-Impression & Domain Soul", 0.15),
    "D2": ("Spatial Architecture & Balance", 0.15),
    "D3": ("Materiality, Lighting & Depth", 0.15),
    "D4": ("Typography, Diacritics & Readability", 0.15),
    "D5": ("Controls, Graphics & Variety", 0.10),
    "D6": ("Chrome, Alignment & Redundancy", 0.10),
    "D7": ("Real Data, States & Edge Cases", 0.10),
    "D8": ("Toolkit Fit & Visual Leverage", 0.10),
}

CEILING_CAPS: Dict[str, Tuple[float, str]] = {
    "media_bleed": (4.5, "CAP-45"),
    "wireframe_spam": (4.5, "CAP-45"),
    "broken_layout": (4.5, "CAP-45"),
    "wrong_os_semantics": (4.5, "CAP-45"),
    "low_craft_graphics": (5.0, "CAP-50"),
    "monogram_crud": (6.0, "CAP-60"),
    "diacritic_kerning": (6.0, "CAP-60"),
    "redundant_chrome": (6.0, "CAP-60"),
    "bottom_void_skew": (6.0, "CAP-60"),
    "flat_widgets_clones": (6.0, "CAP-60"),
    "accent_dilution": (6.0, "CAP-60"),
    "border_cage": (6.0, "CAP-60"),
    "missing_microcraft": (7.5, "CAP-75"),
    "single_state_only": (7.5, "CAP-75"),
}


def parse_scores(raw: str) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for token in [t.strip() for t in raw.split(",") if t.strip()]:
        if "=" not in token:
            raise ValueError(f"Invalid score token '{token}' (expected D1=7.5)")
        k, v = token.split("=", 1)
        key = k.strip().upper()
        if key not in WEIGHTS:
            raise ValueError(f"Unknown dimension '{key}' (valid: {', '.join(WEIGHTS)})")
        val = float(v.strip())
        if not (0.0 <= val <= 10.0):
            raise ValueError(f"Score for {key} out of range 0..10: {val}")
        out[key] = round(val, 2)
    missing = [k for k in WEIGHTS if k not in out]
    if missing:
        raise ValueError(f"Missing dimensions: {', '.join(missing)}")
    return out


def parse_caps(raw: str) -> List[str]:
    if not raw or raw.strip().lower() in {"none", "null", "-"}:
        return []
    caps: List[str] = []
    for token in [t.strip().lower() for t in raw.split(",") if t.strip()]:
        if token not in CEILING_CAPS:
            raise ValueError(f"Unknown cap '{token}' (valid: {', '.join(CEILING_CAPS)})")
        if token not in caps:
            caps.append(token)
    return caps


def classify_verdict(score: float) -> str:
    if score <= 5.5:
        return "REJECT"
    if score < 7.0:
        return "NEEDS_REDESIGN"
    if score < 8.0:
        return "PASS_UTILITY"
    if score < 9.0:
        return "HIGH_CRAFT"
    return "ICONIC"


def evaluate(
    scores: Dict[str, float],
    caps: List[str],
    prev: Optional[float] = None,
    gate: Optional[float] = None,
) -> Dict[str, object]:
    raw_score = round(sum(scores[k] * WEIGHTS[k][1] for k in WEIGHTS) + 1e-9, 2)
    active_cap_val: Optional[float] = None
    active_cap_ids: List[str] = []
    if caps:
        active_cap_val = min(CEILING_CAPS[c][0] for c in caps)
        active_cap_ids = [f"{CEILING_CAPS[c][1]}:{c}" for c in caps]
    final_score = round(min(raw_score, active_cap_val), 2) if active_cap_val is not None else raw_score
    delta = round(final_score - prev, 2) if prev is not None else None
    verdict = classify_verdict(final_score)
    has_hard_cap = any(CEILING_CAPS[c][0] <= 5.0 for c in caps)
    gate_pass: Optional[bool] = None
    if gate is not None:
        gate_pass = (final_score >= gate) and (not has_hard_cap)
    return {
        "raw_score": raw_score,
        "ceiling_cap": active_cap_val,
        "triggered_caps": active_cap_ids,
        "final_score": final_score,
        "prev_score": prev,
        "delta": delta,
        "verdict": verdict,
        "gate_floor": gate,
        "gate_pass": gate_pass,
        "dimensions": {
            k: {
                "label": WEIGHTS[k][0],
                "weight": WEIGHTS[k][1],
                "score": scores[k],
                "weighted": round(scores[k] * WEIGHTS[k][1], 3),
            }
            for k in WEIGHTS
        },
    }


def render_markdown(app: str, result: Dict[str, object]) -> str:
    lines = [
        f"## Independent UI Evaluation — {app}",
        f"- **Final Capped Score**: `{result['final_score']:.2f} / 10.0` (Raw: `{result['raw_score']:.2f}` | Verdict: **{result['verdict']}**)",
    ]
    if result["triggered_caps"]:
        caps_str = ", ".join(result["triggered_caps"])  # type: ignore[arg-type]
        lines.append(f"- **Active Ceiling Cap**: `<= {result['ceiling_cap']:.1f}` ({caps_str})")
    else:
        lines.append("- **Active Ceiling Cap**: `None`")
    if result["delta"] is not None:
        d = float(result["delta"])  # type: ignore[arg-type]
        sign = "+" if d >= 0 else ""
        lines.append(f"- **Delta vs Previous (`{result['prev_score']:.2f}`)**: `{sign}{d:.2f}`")
    if result["gate_pass"] is not None:
        status = "PASS" if result["gate_pass"] else "FAIL"
        lines.append(f"- **Release Gate (`>= {result['gate_floor']:.1f}`, zero CAP-45/CAP-50)**: **{status}**")
    lines.extend(["", "| Axis | Dimension | Weight | Score | Weighted |", "| --- | --- | --- | --- | --- |"])
    dims: Dict[str, Dict[str, object]] = result["dimensions"]  # type: ignore[assignment]
    for k, info in dims.items():
        lines.append(
            f"| {k} | {info['label']} | {int(float(info['weight']) * 100)}% | "
            f"{float(info['score']):.1f} | {float(info['weighted']):.2f} |"
        )
    return "\n".join(lines)


def run_selftest() -> int:
    # 1. Clean-CRUD inflation lock: high raw average MUST be capped at 6.0
    s1 = parse_scores("D1=7,D2=7,D3=7,D4=7,D5=7,D6=7,D7=7,D8=7")
    r1 = evaluate(s1, parse_caps("monogram_crud,diacritic_kerning"), prev=5.0, gate=7.5)
    assert r1["raw_score"] == 7.0
    assert r1["final_score"] == 6.0
    assert r1["delta"] == 1.0
    assert r1["verdict"] == "NEEDS_REDESIGN"
    assert r1["gate_pass"] is False

    # 2. CAP-45 overrides CAP-60 and fails gate even at low floor
    r2 = evaluate(s1, parse_caps("media_bleed,monogram_crud"), gate=4.0)
    assert r2["final_score"] == 4.5
    assert r2["verdict"] == "REJECT"
    assert r2["gate_pass"] is False

    # 3. High-craft clean run passes 8.5 gate
    s3 = parse_scores("D1=8.5,D2=8.5,D3=8.5,D4=9.0,D5=8.5,D6=9.0,D7=8.0,D8=8.5")
    r3 = evaluate(s3, [], prev=6.0, gate=8.5)
    assert r3["final_score"] == 8.58
    assert r3["delta"] == 2.58
    assert r3["verdict"] == "HIGH_CRAFT"
    assert r3["gate_pass"] is True

    # 4. Weakest-Link CAP-50 & Taste CAP-60 enforcement
    r4 = evaluate(s1, parse_caps("low_craft_graphics,accent_dilution,border_cage"), gate=4.5)
    assert r4["final_score"] == 5.0
    assert r4["verdict"] == "REJECT"
    assert r4["gate_pass"] is False

    print("ui_score.py selftest: PASS (4/4 assertions)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent anti-inflation UI score calculator.")
    parser.add_argument("--selftest", action="store_true", help="Run built-in unit self-tests.")
    parser.add_argument("--app", default="Target App", help="Application name.")
    parser.add_argument("--scores", help="Comma-separated D1..D8 scores (e.g., D1=6,D2=6,...).")
    parser.add_argument("--caps", default="", help="Comma-separated triggered ceiling cap IDs.")
    parser.add_argument("--prev", type=float, default=None, help="Previous score for delta mode.")
    parser.add_argument("--gate", type=float, default=None, help="Minimum pass score for gate mode.")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of Markdown.")
    args = parser.parse_args()

    if args.selftest:
        return run_selftest()
    if not args.scores:
        parser.error("--scores is required unless --selftest is set")

    try:
        scores = parse_scores(args.scores)
        caps = parse_caps(args.caps)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    res = evaluate(scores, caps, prev=args.prev, gate=args.gate)
    if args.json:
        print(json.dumps({"app": args.app, **res}, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(args.app, res))
    if res["gate_pass"] is False:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
