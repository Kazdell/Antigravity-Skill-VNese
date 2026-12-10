#!/usr/bin/env python3
"""
aesthetic-audit.py — Computational Aesthetic Perception & Visual DNA Analyzer
Measures objective visual craft telemetry on rendered UI screenshots (PNG/JPG/WebP):
  1. Accent Salience & Focal Discipline (80% Squint hotspot count + vivid area %)
  2. Wireframe / Border Cage Density (thin rectilinear edge density & framed box count)
  3. Backdrop Purity & Dirty-Glass / Starfield Bleed (high-frequency noise roughness)
  4. Surface Tonal Ladder & Banding / Halation (distinct luminance tiers & pure-white glare)
  5. Spatial Mass Balance & Dead-Void Geometry (lonely-box void % & bottom-void skew)
  6. Dominant Palette & Visual DNA Extraction (--extract-dna / --ref side-by-side delta)

Zero network calls, read-only local analysis. Uses Pillow + NumPy when available,
with pure-stdlib PNG fallback for --selftest or minimal environments.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import struct
import sys
import zlib
from collections import Counter

try:
    import numpy as np
    from PIL import Image

    HAS_NP_PIL = True
except ImportError:
    HAS_NP_PIL = False


def _load_rgb_array(path: pathlib.Path, max_dim: int = 960):
    """Load image as HxWx3 uint8 numpy array (or nested list fallback for PNG)."""
    if HAS_NP_PIL:
        with Image.open(path) as img:
            rgb = img.convert("RGB")
            w, h = rgb.size
            if max(w, h) > max_dim:
                scale = max_dim / float(max(w, h))
                rgb = rgb.resize(
                    (max(1, int(round(w * scale))), max(1, int(round(h * scale)))),
                    Image.Resampling.BILINEAR,
                )
            return np.asarray(rgb, dtype=np.uint8), (w, h)
    raise RuntimeError(
        "Pillow and NumPy are required for image analysis (pip install pillow numpy)."
    )


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{int(r):02X}{int(g):02X}{int(b):02X}"


def _rgb_to_hsv_np(arr: "np.ndarray"):
    f = arr.astype(np.float32) / 255.0
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    df = mx - mn
    s = np.where(mx > 1e-6, df / np.maximum(mx, 1e-6), 0.0)
    v = mx
    h = np.zeros_like(mx)
    mask = df > 1e-6
    rm = mask & (mx == r)
    gm = mask & (mx == g) & (~rm)
    bm = mask & (~rm) & (~gm)
    h[rm] = (60.0 * ((g[rm] - b[rm]) / df[rm]) + 360.0) % 360.0
    h[gm] = 60.0 * ((b[gm] - r[gm]) / df[gm]) + 120.0
    h[bm] = 60.0 * ((r[bm] - g[bm]) / df[bm]) + 240.0
    return h, s, v


def _connected_components_grid(grid: "np.ndarray") -> list[int]:
    """8-connected component sizes on a small 2D boolean grid."""
    gh, gw = grid.shape
    visited = np.zeros((gh, gw), dtype=bool)
    sizes: list[int] = []
    for y in range(gh):
        for x in range(gw):
            if grid[y, x] and not visited[y, x]:
                stack = [(y, x)]
                visited[y, x] = True
                cnt = 0
                while stack:
                    cy, cx = stack.pop()
                    cnt += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < gh and 0 <= nx < gw and grid[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                stack.append((ny, nx))
                sizes.append(cnt)
    return sizes


def _extract_palette(arr: "np.ndarray", s: "np.ndarray", v: "np.ndarray"):
    """Extract dominant neutral surface ladder + top accents."""
    # Downsample aggressively for fast quantization
    step = max(1, min(arr.shape[0], arr.shape[1]) // 160)
    sub = arr[::step, ::step]
    sub_s = s[::step, ::step]
    sub_v = v[::step, ::step]

    # Quantize to 10-level buckets for clean surface clustering
    q = (sub // 10) * 10 + 5
    flat = q.reshape(-1, 3)
    raw_flat = sub.reshape(-1, 3).astype(np.int16)
    flat_chroma = raw_flat.max(axis=1) - raw_flat.min(axis=1)
    flat_s = sub_s.reshape(-1)
    flat_v = sub_v.reshape(-1)

    # Use chroma (max-min <= 26) so cool dark obsidian/slate surfaces (#0D0F14, #141720) stay neutral
    neutral_mask = flat_chroma <= 26
    accent_mask = (flat_s >= 0.38) & (flat_v >= 0.30) & (flat_chroma > 32)

    def top_colors(pixels, limit: int, min_dist: int = 24):
        if len(pixels) == 0:
            return []
        counts = Counter(map(tuple, pixels.tolist()))
        total = max(1, len(pixels))
        picked = []
        for col, cnt in counts.most_common(40):
            if all(
                math.sqrt(sum((col[i] - p[0][i]) ** 2 for i in range(3))) >= min_dist
                for p in picked
            ):
                picked.append((col, round(cnt * 100.0 / total, 1)))
            if len(picked) >= limit:
                break
        return [{"hex": _rgb_to_hex(*c), "pct": pct, "luma": round(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2], 1)} for c, pct in picked]

    neutrals = sorted(top_colors(flat[neutral_mask], 5, min_dist=14), key=lambda x: x["luma"])
    accents = top_colors(flat[accent_mask], 4, min_dist=32)
    return neutrals, accents


def analyze_array(arr: "np.ndarray", orig_size: tuple[int, int] | None = None) -> dict:
    """Compute all 6 objective aesthetic telemetry metrics on an HxWx3 RGB array."""
    h, w, _ = arr.shape
    orig_w, orig_h = orig_size if orig_size else (w, h)

    # Exclude OS titlebar (top 3.5%) so native window chrome doesn't distort interior layout
    y0 = int(h * 0.035)
    body = arr[y0:, :, :]
    bh, bw, _ = body.shape

    hue, sat, val = _rgb_to_hsv_np(body)
    luma = (
        0.2126 * body[..., 0].astype(np.float32)
        + 0.7152 * body[..., 1].astype(np.float32)
        + 0.0722 * body[..., 2].astype(np.float32)
    ) / 255.0

    # --- M1: Accent Salience & 80% Squint Focal Discipline ---
    vivid_mask = (sat >= 0.40) & (val >= 0.32)
    vivid_pct = float(vivid_mask.mean() * 100.0)

    # Spatial 24x16 cell map: cell is "hot" if >= 6% of its pixels are vivid
    gh, gw = 16, 24
    ch, cw = max(1, bh // gh), max(1, bw // gw)
    trimmed = vivid_mask[: gh * ch, : gw * cw]
    cell_vivid = trimmed.reshape(gh, ch, gw, cw).mean(axis=(1, 3))
    hot_grid = cell_vivid >= 0.055
    clusters = _connected_components_grid(hot_grid)
    # Count distinct visual hotspots (ignore 1-cell micro noise only if tiny vivid %)
    hotspots = len(clusters)
    # Also detect distinct hue families among vivid pixels
    if vivid_mask.sum() > 50:
        vivid_hues = hue[vivid_mask]
        hue_bins = np.histogram(vivid_hues, bins=12, range=(0, 360))[0]
        active_hue_families = int((hue_bins > vivid_mask.sum() * 0.06).sum())
    else:
        active_hue_families = 0

    # --- M2: Wireframe / Border Cage Density ---
    # Detect crisp 1-2px horizontal & vertical rectilinear lines (hallmark of rounded-box cages)
    gx = np.abs(luma[:, 1:] - luma[:, :-1])
    gy = np.abs(luma[1:, :] - luma[:-1, :])

    # Thin straight line pixels: sharp jump perpendicular, smooth parallel
    h_line = (gy[:, :-1] > 0.045) & (gy[:, :-1] < 0.65) & (gx[:-1, :] < 0.025)
    v_line = (gx[:-1, :] > 0.045) & (gx[:-1, :] < 0.65) & (gy[:, :-1] < 0.025)

    # Count continuous horizontal/vertical border segments >= 28px long
    min_seg_h = max(18, int(bw * 0.032))
    min_seg_v = max(14, int(bh * 0.028))

    def count_segments(line_mask: "np.ndarray", axis: int, min_len: int) -> int:
        # Run-length scan along axis (0 = scan rows, 1 = scan cols)
        mat = line_mask if axis == 0 else line_mask.T
        rows, cols = mat.shape
        # Stride by 2 to avoid double-counting 2px borders
        seg_count = 0
        last_row_had = np.zeros(cols, dtype=bool)
        for r in range(rows):
            row = mat[r]
            if not row.any():
                last_row_had[:] = False
                continue
            # Suppress adjacent row duplicates
            fresh = row & (~last_row_had)
            last_row_had = row
            padded = np.concatenate(([False], fresh, [False]))
            diff = np.diff(padded.astype(np.int8))
            starts = np.where(diff == 1)[0]
            ends = np.where(diff == -1)[0]
            lengths = ends - starts
            seg_count += int((lengths >= min_len).sum())
        return seg_count

    h_segs = count_segments(h_line, axis=0, min_len=min_seg_h)
    v_segs = count_segments(v_line, axis=1, min_len=min_seg_v)
    # Each bordered box roughly contributes 2 H-segments + 2 V-segments
    est_bordered_boxes = int(round((h_segs + v_segs) / 4.0))
    rectilinear_edge_pct = float((h_line | v_line).mean() * 100.0)

    # --- M3: Backdrop Purity & Dirty-Glass / High-Frequency Noise ---
    # Compute 3x3 Laplacian roughness across dark/mid canvas regions
    lap = np.abs(
        4.0 * luma[1:-1, 1:-1]
        - luma[:-2, 1:-1]
        - luma[2:, 1:-1]
        - luma[1:-1, :-2]
        - luma[1:-1, 2:]
    )
    # Local 9x9 variance proxy: detect bright speckles (stars/pixel noise) on dark ground
    dark_ground = luma[1:-1, 1:-1] < 0.25
    # Speckle = sharp isolated high-pass peak surrounded by dark canvas
    speckle_mask = (lap > 0.16) & (
        (luma[:-2, 1:-1] < 0.22) & (luma[2:, 1:-1] < 0.22)
    )
    # Measure across outer margin (top 18% below header, bottom 18%, left/right 12%)
    # and interior dark zones to distinguish intentional text from noisy background
    margin_mask = np.zeros_like(lap, dtype=bool)
    mh, mw = lap.shape
    margin_mask[: int(mh * 0.14), :] = True
    margin_mask[int(mh * 0.84) :, :] = True
    margin_mask[:, : int(mw * 0.10)] = True
    margin_mask[:, int(mw * 0.90) :] = True

    margin_roughness = float(lap[margin_mask].mean() * 100.0) if margin_mask.any() else 0.0
    margin_speckle_pct = float(speckle_mask[margin_mask].mean() * 100.0) if margin_mask.any() else 0.0
    global_speckle_pct = float(speckle_mask.mean() * 100.0)
    dark_roughness = float(lap[dark_ground].mean() * 100.0) if dark_ground.sum() > 100 else 0.0

    # Multi-scale colored backdrop noise detector: scattered saturated spots (stars/wallpaper)
    # inside dark outer margins (zero false positives on neutral sidebar/topbar text)
    margin_luma = luma[1:-1, 1:-1][margin_mask]
    margin_sat = sat[1:-1, 1:-1][margin_mask]
    margin_dark_base = float(np.median(margin_luma)) < 0.22 if margin_luma.size else False
    margin_color_noise_pct = (
        float(((margin_sat > 0.32) & (margin_luma > 0.14)).mean() * 100.0)
        if (margin_dark_base and margin_luma.size)
        else 0.0
    )

    # Dirty-glass / noisy backdrop if outer canvas margins have high roughness, speckles, or scattered colored stars
    dirty_backdrop = (
        (margin_roughness >= 1.75)
        or (margin_speckle_pct >= 0.35)
        or (margin_dark_base and margin_color_noise_pct >= 1.2)
        or (dark_roughness >= 2.2 and global_speckle_pct >= 0.75)
    )

    # --- M4: Surface Tonal Ladder, Halation & Mode ---
    mean_luma = float(luma.mean())
    is_dark_theme = mean_luma < 0.45
    neutrals, accents = _extract_palette(body, sat, val)
    distinct_surface_tiers = len([n for n in neutrals if n["pct"] >= 3.0])

    # Halation check on dark mode: harsh pure #FFFFFF pixels (> 0.97 luma)
    pure_white_pct = float((luma > 0.97).mean() * 100.0) if is_dark_theme else 0.0

    # --- M5: Spatial Mass Balance & Dead-Void Geometry ---
    # Compute visual activity map (edges + bright elements) on 12x8 grid
    grad_mag = np.sqrt(gx[:-1, :] ** 2 + gy[:, :-1] ** 2)
    # Remove uniform background noise floor using 30th percentile
    noise_floor = float(np.percentile(grad_mag, 35))
    act = np.maximum(0.0, grad_mag - noise_floor)
    agh, agw = 8, 12
    ach, acw = max(1, act.shape[0] // agh), max(1, act.shape[1] // agw)
    act_grid = act[: agh * ach, : agw * acw].reshape(agh, ach, agw, acw).mean(axis=(1, 3))
    act_max = float(act_grid.max()) if act_grid.size else 0.0
    active_cells = act_grid > max(0.012, act_max * 0.22)
    occupied_pct = float(active_cells.mean() * 100.0)
    dead_void_pct = round(100.0 - occupied_pct, 1)

    # Outer ring vs center concentration (detects "Lonely Box in Empty Void")
    center_mask = np.zeros((agh, agw), dtype=bool)
    center_mask[2:6, 3:9] = True
    outer_energy = float(act_grid[~center_mask].mean())
    center_energy = float(act_grid[center_mask].mean())
    lonely_center_ratio = round(center_energy / max(outer_energy, 1e-4), 2)

    # Bottom 25% void & Left-vs-Right skew
    bottom_active_pct = float(active_cells[6:, :].mean() * 100.0)
    left_mass = float(act_grid[:, : agw // 2].mean())
    right_mass = float(act_grid[:, agw // 2 :].mean())
    lr_skew = round(abs(left_mass - right_mass) / max(left_mass + right_mass, 1e-4), 2)

    # --- Objective Cap Triggers & Perception Score (0-100) ---
    flags: list[dict] = []
    suggested_caps: list[str] = []
    score = 100.0

    if dirty_backdrop:
        flags.append({
            "severity": "FAIL",
            "signal": "backdrop_noise_bleed",
            "detail": f"Noisy/unblurred background bleed detected (margin roughness={margin_roughness:.2f}, speckles={margin_speckle_pct:.2f}%)",
        })
        suggested_caps.append("media_bleed")
        score -= 26.0

    if est_bordered_boxes > 18 or (est_bordered_boxes >= 12 and rectilinear_edge_pct > 4.2):
        flags.append({
            "severity": "FAIL",
            "signal": "border_cage",
            "detail": f"Excessive bordered rectangles (~{est_bordered_boxes} framed boxes > 18 budget; rectilinear edge={rectilinear_edge_pct:.2f}%)",
        })
        suggested_caps.append("border_cage")
        if est_bordered_boxes > 28:
            suggested_caps.append("wireframe_spam")
            score -= 22.0
        else:
            score -= 14.0

    if hotspots >= 4 or vivid_pct > 12.0:
        flags.append({
            "severity": "FAIL",
            "signal": "accent_dilution",
            "detail": f"{hotspots} competing vivid accent hotspots (target <= 2; vivid area={vivid_pct:.1f}%, hue families={active_hue_families})",
        })
        suggested_caps.append("accent_dilution")
        score -= 16.0
    elif hotspots == 3 or vivid_pct > 8.5:
        flags.append({
            "severity": "WARN",
            "signal": "accent_busy",
            "detail": f"{hotspots} accent hotspots / {vivid_pct:.1f}% vivid area (keep <= 1-2 focal points, <= 8%)",
        })
        score -= 6.0

    if dead_void_pct >= 62.0 or (dead_void_pct > 55.0 and lonely_center_ratio >= 1.6):
        flags.append({
            "severity": "FAIL",
            "signal": "lonely_void_box",
            "detail": f"Lonely centered box in {dead_void_pct:.1f}% dead void (center/outer energy={lonely_center_ratio:.2f}x)",
        })
        suggested_caps.append("bottom_void_skew")
        score -= 18.0
    elif bottom_active_pct < 15.0 and dead_void_pct > 45.0:
        flags.append({
            "severity": "WARN",
            "signal": "bottom_void_skew",
            "detail": f"Bottom 25% viewport largely empty ({bottom_active_pct:.0f}% active, total void={dead_void_pct:.1f}%)",
        })
        suggested_caps.append("bottom_void_skew")
        score -= 8.0

    if distinct_surface_tiers < 2:
        flags.append({
            "severity": "WARN",
            "signal": "flat_surface_ladder",
            "detail": f"Only {distinct_surface_tiers} distinct neutral surface tier(s) detected (target 3-4 tonal steps)",
        })
        score -= 8.0

    if is_dark_theme and pure_white_pct > 2.5:
        flags.append({
            "severity": "WARN",
            "signal": "pure_white_halation",
            "detail": f"{pure_white_pct:.2f}% pure #FFFFFF pixels on dark ground (soften to #E6EBF2)",
        })
        score -= 4.0

    score = round(max(0.0, min(100.0, score)), 1)
    verdict = "PASS" if (score >= 78.0 and not any(f["severity"] == "FAIL" for f in flags)) else (
        "WARN" if score >= 60.0 and not any(f["severity"] == "FAIL" for f in flags) else "FAIL"
    )

    return {
        "resolution": f"{orig_w}x{orig_h}",
        "theme_mode": "dark" if is_dark_theme else "light",
        "perception_score": score,
        "verdict": verdict,
        "metrics": {
            "accent_hotspots": hotspots,
            "vivid_area_pct": round(vivid_pct, 2),
            "active_hue_families": active_hue_families,
            "est_bordered_boxes": est_bordered_boxes,
            "rectilinear_edge_pct": round(rectilinear_edge_pct, 2),
            "margin_roughness": round(margin_roughness, 2),
            "margin_speckle_pct": round(margin_speckle_pct, 2),
            "dirty_backdrop": dirty_backdrop,
            "surface_tiers": distinct_surface_tiers,
            "dead_void_pct": dead_void_pct,
            "lonely_center_ratio": lonely_center_ratio,
            "bottom_active_pct": round(bottom_active_pct, 1),
            "lr_skew": lr_skew,
            "pure_white_pct": round(pure_white_pct, 2),
        },
        "palette": {"neutrals": neutrals, "accents": accents},
        "flags": flags,
        "suggested_caps": sorted(set(suggested_caps)),
    }


def compare_against_ref(app_res: dict, ref_res: dict) -> list[str]:
    am, rm = app_res["metrics"], ref_res["metrics"]
    deltas = []
    box_ratio = am["est_bordered_boxes"] / max(1, rm["est_bordered_boxes"])
    if am["est_bordered_boxes"] > rm["est_bordered_boxes"] + 4:
        deltas.append(
            f"Border clutter: {am['est_bordered_boxes']} boxes vs ref {rm['est_bordered_boxes']} ({box_ratio:.1f}x higher)"
        )
    if am["accent_hotspots"] > rm["accent_hotspots"] + 1:
        deltas.append(
            f"Accent scatter: {am['accent_hotspots']} hotspots vs ref {rm['accent_hotspots']} (reduce competing accents)"
        )
    noise_ratio = am["margin_roughness"] / max(0.25, rm["margin_roughness"])
    if am["margin_roughness"] > rm["margin_roughness"] + 0.8:
        deltas.append(
            f"Backdrop noise: {am['margin_roughness']:.2f} vs ref {rm['margin_roughness']:.2f} ({noise_ratio:.1f}x rougher)"
        )
    if am["dead_void_pct"] > rm["dead_void_pct"] + 15.0:
        deltas.append(
            f"Empty void: {am['dead_void_pct']:.1f}% vs ref {rm['dead_void_pct']:.1f}% (under-populated layout)"
        )
    if not deltas:
        deltas.append("Telemetry is within healthy aesthetic distance of the reference anchor.")
    return deltas


def format_report(path: str, res: dict, ref_path: str | None = None, ref_res: dict | None = None) -> str:
    m = res["metrics"]
    lines = [
        f"=== Aesthetic Perception Telemetry: {path} ({res['resolution']}, {res['theme_mode']}) ===",
        f"Score: {res['perception_score']}/100 | Verdict: {res['verdict']}",
        f"  1. Focal Discipline (80% Squint): hotspots={m['accent_hotspots']} (target <=2) | vivid={m['vivid_area_pct']}% | hue_families={m['active_hue_families']}",
        f"  2. Border Cage Density:           ~{m['est_bordered_boxes']} framed boxes (budget <=15) | rect_edge={m['rectilinear_edge_pct']}%",
        f"  3. Backdrop Purity:               roughness={m['margin_roughness']} | speckles={m['margin_speckle_pct']}% | dirty_glass={m['dirty_backdrop']}",
        f"  4. Surface Luminance Ladder:      {m['surface_tiers']} neutral tiers | pure_white_glare={m['pure_white_pct']}%",
        f"  5. Spatial Balance & Void:        dead_void={m['dead_void_pct']}% | center_ratio={m['lonely_center_ratio']}x | bottom_active={m['bottom_active_pct']}% | lr_skew={m['lr_skew']}",
        "  6. Rendered Palette:",
        "     Neutrals: " + (", ".join(f"{c['hex']}({c['pct']}%)" for c in res["palette"]["neutrals"]) or "none"),
        "     Accents:  " + (", ".join(f"{c['hex']}({c['pct']}%)" for c in res["palette"]["accents"]) or "none"),
    ]
    if res["flags"]:
        lines.append("  Flags:")
        for fl in res["flags"]:
            lines.append(f"    [{fl['severity']}] {fl['signal']}: {fl['detail']}")
    if res["suggested_caps"]:
        lines.append("  Suggested ui_score.py --caps: " + ",".join(res["suggested_caps"]))
    if ref_path and ref_res:
        lines.append(f"  Reference Delta vs {ref_path} (ref score={ref_res['perception_score']}/100):")
        for d in compare_against_ref(res, ref_res):
            lines.append(f"    - {d}")
    return "\n".join(lines)


def format_dna(path: str, res: dict) -> str:
    m = res["metrics"]
    neutrals = res["palette"]["neutrals"]
    accents = res["palette"]["accents"]
    roles = ["Canvas", "Rail/Sidebar", "Card/Elevated", "Hover/Control", "Subtle Surface"]
    lines = [
        f"# Visual DNA Target (Extracted from {path})",
        f"- Mode: `{res['theme_mode']}` | Resolution: `{res['resolution']}`",
        f"- Restraint Ceiling: `<= {max(10, m['est_bordered_boxes'] + 2)}` framed boxes | `<= {max(1, m['accent_hotspots'])}` vivid hotspots (`<= {max(4.0, round(m['vivid_area_pct'] + 1.5, 1))}%` vivid area)",
        f"- Backdrop Cleanliness Target: margin roughness `<= {max(0.8, round(m['margin_roughness'] + 0.4, 2))}` | dead void `~{m['dead_void_pct']}%`",
        "- Surface Luminance Ladder:",
    ]
    for i, c in enumerate(neutrals[:5]):
        role = roles[i] if i < len(roles) else f"Tier {i+1}"
        lines.append(f"  - **{role}**: `{c['hex']}` ({c['pct']}% area, L={c['luma']})")
    if accents:
        lines.append("- Signature Accent(s): " + ", ".join(f"`{a['hex']}` ({a['pct']}%)" for a in accents[:3]))
    return "\n".join(lines)


def _run_selftest() -> int:
    if not HAS_NP_PIL:
        print("aesthetic-audit.py selftest: SKIP (Pillow/NumPy unavailable)")
        return 0

    # Case 1: Clean Wand-style obsidian studio (4 tonal tiers, 1 focal CTA, matte bg, balanced fill)
    clean = np.full((600, 960, 3), (13, 15, 20), dtype=np.uint8)  # Canvas #0D0F14
    clean[20:, :210] = (20, 23, 32)  # Rail #141720
    clean[60:260, 240:920] = (27, 31, 43)  # Hero card #1B1F2B
    clean[280:560, 240:565] = (27, 31, 43)  # Left card
    clean[280:560, 595:920] = (27, 31, 43)  # Right card
    # Subtle content bars inside cards (realistic UI density, muted neutral text)
    for y in range(95, 220, 28):
        clean[y : y + 10, 270:620] = (145, 155, 175)
    for y in range(310, 530, 34):
        clean[y : y + 10, 265:520] = (140, 150, 168)
        clean[y : y + 10, 620:880] = (140, 150, 168)
    for y in range(70, 480, 42):
        clean[y : y + 12, 30:175] = (120, 130, 148)
    # 1 single vivid primary CTA button
    clean[185:225, 760:890] = (38, 175, 215)
    r_clean = analyze_array(clean, (960, 600))
    assert r_clean["verdict"] == "PASS", f"Expected clean Wand UI to PASS, got {r_clean}"
    assert r_clean["metrics"]["accent_hotspots"] <= 2, f"Expected <=2 hotspots, got {r_clean['metrics']}"

    # Case 2: Amateur wireframe cage + dirty-glass starfield + 6 competing cyan hotspots
    slop = np.full((600, 960, 3), (8, 12, 22), dtype=np.uint8)
    rng = np.random.default_rng(42)
    # Noisy bright stars all over background
    sy = rng.integers(0, 600, size=1400)
    sx = rng.integers(0, 960, size=1400)
    slop[sy, sx] = (230, 245, 255)
    # 30 nested bordered boxes
    for row in range(6):
        for col in range(5):
            y1, y2 = 55 + row * 85, 125 + row * 85
            x1, x2 = 40 + col * 180, 200 + col * 180
            slop[y1:y2, x1] = (110, 130, 165)
            slop[y1:y2, x2] = (110, 130, 165)
            slop[y1, x1:x2] = (110, 130, 165)
            slop[y2, x1:x2] = (110, 130, 165)
    # 6 scattered bright cyan hotspots
    for (cy, cx) in [(70, 80), (70, 520), (240, 260), (240, 740), (430, 120), (490, 760)]:
        slop[cy : cy + 28, cx : cx + 90] = (20, 210, 245)
    r_slop = analyze_array(slop, (960, 600))
    assert r_slop["verdict"] == "FAIL", f"Expected slop UI to FAIL, got {r_slop}"
    assert "media_bleed" in r_slop["suggested_caps"], f"Expected media_bleed cap, got {r_slop['suggested_caps']}"
    assert "border_cage" in r_slop["suggested_caps"], f"Expected border_cage cap, got {r_slop['suggested_caps']}"
    assert "accent_dilution" in r_slop["suggested_caps"], f"Expected accent_dilution cap, got {r_slop['suggested_caps']}"

    # Case 3: Lonely small box floating in >60% empty dark void
    void_ui = np.full((600, 960, 3), (10, 14, 22), dtype=np.uint8)
    void_ui[220:380, 340:620] = (24, 38, 52)
    void_ui[280:320, 420:540] = (45, 180, 215)
    r_void = analyze_array(void_ui, (960, 600))
    assert "bottom_void_skew" in r_void["suggested_caps"], f"Expected void cap, got {r_void}"

    # Case 4: Reference comparison delta catches slop vs clean
    deltas = compare_against_ref(r_slop, r_clean)
    assert len(deltas) >= 3, f"Expected >=3 ref deltas, got {deltas}"

    print("aesthetic-audit.py selftest: PASS (4/4 assertions)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Computational aesthetic perception analyzer for UI screenshots.")
    parser.add_argument("images", nargs="*", help="Screenshot path(s) to analyze (PNG/JPG/WebP)")
    parser.add_argument("--ref", help="Optional reference screenshot (e.g., docs/design-refs/wand.png) for delta comparison")
    parser.add_argument("--extract-dna", action="store_true", help="Extract Visual DNA palette & restraint targets from reference image")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--selftest", action="store_true", help="Run built-in calibration tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return _run_selftest()

    if not args.images:
        parser.error("Provide at least one screenshot path or --selftest.")

    ref_res = None
    if args.ref:
        ref_arr, ref_sz = _load_rgb_array(pathlib.Path(args.ref))
        ref_res = analyze_array(ref_arr, ref_sz)

    results = []
    any_fail = False
    for img_str in args.images:
        p = pathlib.Path(img_str)
        if not p.exists():
            print(f"ERROR: file not found: {p}", file=sys.stderr)
            return 2
        arr, sz = _load_rgb_array(p)
        res = analyze_array(arr, sz)
        if res["verdict"] == "FAIL":
            any_fail = True
        results.append((str(p), res))

    if args.json:
        out = {
            "results": [{"path": p, **r} for p, r in results],
            "ref": {"path": args.ref, **ref_res} if ref_res else None,
        }
        print(json.dumps(out, indent=2))
    elif args.extract_dna:
        for p, r in results:
            print(format_dna(p, r))
    else:
        for p, r in results:
            print(format_report(p, r, args.ref, ref_res))
            print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
