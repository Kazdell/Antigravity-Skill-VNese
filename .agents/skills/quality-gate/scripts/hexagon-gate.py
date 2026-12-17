#!/usr/bin/env python3
"""
Octagon/Hexagon Release Gate Calculator & Token-Lean Radar Generator (0 external deps).
- Enforces Floor Gate (default 7.5/10 on EVERY axis; no averaging rescue).
- Enforces No-Evidence-No-Score hard caps deterministically.
- --mode octagon (default, 8 axes) | hexagon (legacy 6 axes).
- Desktop idle CPU rule and Goldfish worker status rule.
- Persists versioned git-tagged score history (.qa/release-gate-history.json),
  with 6->8 axis backward-compatible mapping (missing axes = None, never fake 0.0).
- Renders compact generative_ui HTML/SVG N-gon radar + Markdown report.
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sys
import tempfile
from typing import Any

OCTAGON_AXES = [
    ("availability", "Availability", "Sẵn sàng & Hồi phục", "availability_checked", 5.0),
    ("reliability", "Reliability", "Tin cậy & Đúng đắn", "build_test_ran", 4.0),
    ("performance", "Performance", "Hiệu năng & Tài nguyên", "perf_measured", 5.0),
    ("scalability", "Scalability", "Khả năng mở rộng", "scalability_checked", 5.5),
    ("maintainability", "Maintainability", "Bảo trì & Sạch code", "maintainability_checked", 5.5),
    ("security", "Security", "Bảo mật & An toàn OS", "security_scanned", 5.0),
    ("ux_visual", "UX & Visual", "Trải nghiệm & Thị giác", "visual_inspected", 3.0),
    ("observability_shipping", "Obs & Shipping", "Giám sát & Phát hành", "observability_checked", 6.0),
]

HEXAGON_AXES = [
    ("reliability", "Reliability", "Tính đúng & ổn định", "build_test_ran", 4.0),
    ("performance", "Performance", "Hiệu năng & độ gọn", "perf_measured", 5.0),
    ("visual", "Visual Craft", "Thẩm mỹ & thị giác", "visual_inspected", 3.0),
    ("usability", "Usability", "Trải nghiệm & UX", "ux_checked", 5.0),
    ("security", "Security", "An toàn & tin cậy", "security_scanned", 5.0),
    ("shipping", "Shipping", "Sẵn sàng phát hành", "shipping_checked", 6.0),
]

AXES = OCTAGON_AXES  # default
VISUAL_KEYS = ("visual", "ux_visual")
DEFAULT_FLOOR = 7.5
IDLE_CPU_LIMIT = 10.0
IDLE_CPU_CAP = 6.5


def axes_for(mode: str) -> list[tuple[str, str, str, str, float]]:
    return HEXAGON_AXES if mode == "hexagon" else OCTAGON_AXES


def clamp(value: Any, lo: float = 0.0, hi: float = 10.0) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        v = 0.0
    return round(max(lo, min(hi, v)), 1)


def _num(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return clamp(value)
    except (TypeError, ValueError):
        return None


def evaluate_gate(
    payload: dict[str, Any],
    floor_override: float | None = None,
    git_ref_override: str | None = None,
    mode: str = "octagon",
) -> dict[str, Any]:
    axes_def = axes_for(mode)
    floor = clamp(floor_override if floor_override is not None else payload.get("floor", DEFAULT_FLOOR))
    flags = payload.get("evidence_flags") or {}
    raw_axes = payload.get("axes") or {}
    git_ref = str(git_ref_override or payload.get("git_ref") or "").strip()
    app_type = str(payload.get("app_type") or "app")

    evaluated: list[dict[str, Any]] = []
    blockers: list[dict[str, Any]] = []

    for key, label, vi_label, flag_key, cap_limit in axes_def:
        entry = raw_axes.get(key) or {}
        raw_score = clamp(entry.get("score", 0.0))
        evidence = str(entry.get("evidence", "")).strip() or "No evidence provided"
        gap = str(entry.get("gap", "")).strip() or "None"
        has_flag = bool(flags.get(flag_key, False))

        score = raw_score
        reasons: list[str] = []
        if not has_flag:
            score = min(score, cap_limit)
            reasons.append(f"Capped <= {cap_limit:.1f} (missing {flag_key})")
        if key == "performance" and app_type == "desktop":
            idle = payload.get("idle_cpu_pct")
            if isinstance(idle, (int, float)) and not isinstance(idle, bool) and idle > IDLE_CPU_LIMIT:
                score = min(score, IDLE_CPU_CAP)
                reasons.append(f"Capped <= {IDLE_CPU_CAP:.1f} (Idle CPU > 10%: {idle:.1f}%)")
        capped = bool(reasons)
        cap_reason = "; ".join(reasons)

        passed = score >= floor and not (key in VISUAL_KEYS and not has_flag)
        row = {
            "k": key, "l": label, "vi": vi_label, "s": score,
            "d": round(score - floor, 1), "ok": passed, "cap": capped,
            "cr": cap_reason, "ev": evidence, "g": gap,
        }
        evaluated.append(row)
        if not passed:
            blockers.append({
                "axis": label, "score": score, "needed": round(floor - score, 1),
                "reason": cap_reason or gap,
            })

    goldfish: list[dict[str, str]] = []
    gw = payload.get("goldfish_workers")
    force_no_go = False
    if isinstance(gw, dict):
        for name, val in gw.items():
            status = str(val.get("status") if isinstance(val, dict) else val).strip()
            goldfish.append({"name": str(name), "status": status})
            if status != "completed":
                force_no_go = True
                blockers.append({
                    "axis": f"Goldfish worker {name}: {status}", "score": 0.0, "needed": 0.0,
                    "reason": "Reviewer did not complete (not run != 0 findings)", "goldfish": True,
                })

    verdict = "GO" if all(a["ok"] for a in evaluated) and not force_no_go else "NO-GO"
    scores = [a["s"] for a in evaluated]

    return {
        "app": str(payload.get("app") or "App"),
        "version": str(payload.get("version") or "v1.0"),
        "git_ref": git_ref,
        "app_type": app_type,
        "mode": mode,
        "floor": floor,
        "verdict": verdict,
        "pass_count": sum(1 for a in evaluated if a["ok"]),
        "total_axes": len(evaluated),
        "min_score": min(scores),
        "avg_score": round(sum(scores) / len(scores), 2),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "axes": evaluated,
        "blockers": blockers,
        "goldfish": goldfish,
        "screenshots": list(payload.get("screenshots") or []),
    }


def map_scores(scores: Any, axes: list[dict[str, Any]]) -> list[float | None]:
    """Map a history score dict onto current axes; None where unknown (no fake 0.0)."""
    if not isinstance(scores, dict):
        return [None] * len(axes)
    out: list[float | None] = []
    for a in axes:
        k = a["k"]
        v = _num(scores.get(k)) if k in scores else None
        if v is None:
            if k == "ux_visual":
                parts = [x for x in (_num(scores.get("visual")), _num(scores.get("usability"))) if x is not None]
                v = min(parts) if parts else None
            elif k == "observability_shipping":
                v = _num(scores.get("shipping"))
            elif k == "visual":
                v = _num(scores.get("ux_visual"))
            elif k == "usability":
                v = _num(scores.get("ux_visual"))
            elif k == "shipping":
                v = _num(scores.get("observability_shipping"))
        out.append(v)
    return out


def load_and_update_history(
    history_path: pathlib.Path | None,
    result: dict[str, Any],
    readonly: bool = False,
) -> list[dict[str, Any]]:
    if history_path is None:
        return []
    records: list[dict[str, Any]] = []
    if history_path.exists():
        try:
            loaded = json.loads(history_path.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                records = [r for r in loaded if isinstance(r, dict)]
        except (OSError, ValueError):
            records = []

    prior = list(records[-12:])
    if not readonly:
        snapshot = {
            "version": result["version"],
            "git_ref": result["git_ref"],
            "timestamp": result["timestamp"],
            "mode": result["mode"],
            "verdict": result["verdict"],
            "floor": result["floor"],
            "min_score": result["min_score"],
            "avg_score": result["avg_score"],
            "scores": {a["k"]: a["s"] for a in result["axes"]},
        }
        records.append(snapshot)
        records = records[-25:]
        history_path.parent.mkdir(parents=True, exist_ok=True)
        history_path.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return prior


HTML_TEMPLATE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>
<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
<style>.rw{display:flex;align-items:center;gap:.5rem;width:100%;text-align:left;padding:.3rem .5rem;border-radius:.25rem;border:1px solid transparent}.rw:hover{border-color:var(--card-border)}.rw.on{border-color:var(--border);background:var(--card)}.mn{font-family:ui-monospace,monospace;font-variant-numeric:tabular-nums;font-size:12px}</style>
</head><body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">
<div class="py-2 space-y-2.5 min-w-0">
<div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-[var(--card-border)]"><div id="hdr" class="flex items-center gap-2 min-w-0"></div><div id="cmp-box" class="flex items-center gap-1.5 text-xs text-[var(--muted-foreground)]"></div></div>
<div class="grid grid-cols-1 sm:grid-cols-[368px_1fr] gap-3 items-center min-w-0">
<div class="w-full flex justify-center overflow-x-auto"><svg id="rad" viewBox="0 0 368 252" width="368" height="252" class="max-w-full h-auto" role="img" aria-label="Quality Radar"></svg></div>
<div class="min-w-0 space-y-0.5"><div id="tbl" class="space-y-0.5"></div><div class="flex justify-between pt-1.5 px-2 text-xs text-[var(--muted-foreground)]"><span>Dashed = floor / before</span><span>Click axis for evidence</span></div></div>
</div>
<div id="gf" class="text-xs min-w-0"></div>
<div id="det" class="pt-2 border-t border-[var(--card-border)] text-xs space-y-1 min-w-0"></div>
</div>
<script>
const D=__DATA__,N=D.ax.length,CX=184,CY=126,R=78;
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const F=v=>v==null?'—':v.toFixed(1);
const pt=(i,v)=>{const a=(-90+i*(360/N))*Math.PI/180,d=R*(v/10);return[+(CX+d*Math.cos(a)).toFixed(1),+(CY+d*Math.sin(a)).toFixed(1)]};
const poly=vs=>vs.map((v,i)=>v==null?null:pt(i,v).join(',')).filter(Boolean).join(' ');
const Z=v=>Array(N).fill(v);
let sel=D.ax.reduce((b,a,i)=>a.s<D.ax[b].s?i:b,0),cmp=D.hist.length?0:-1;
function draw(){
const col=D.v==='GO'?'var(--success)':'var(--error)',ref=D.ref?` · ${E(D.ref)}`:'',prev=cmp>=0?D.hist[cmp]:null;
document.getElementById('hdr').innerHTML=`<span class="px-2 py-0.5 mn font-semibold border rounded" style="color:${col};border-color:${col}">${D.v}</span><span class="text-sm font-semibold truncate">${E(D.app)} ${E(D.ver)}</span><span class="mn text-[var(--muted-foreground)]">${D.ok}/${N} pass · min ${D.min.toFixed(1)} · floor ${D.fl.toFixed(1)} · ${E(D.mode)}${ref}</span>`;
let s=[2.5,5,7.5,10].map(l=>`<polygon points="${poly(Z(l))}" fill="none" stroke="var(--card-border)"/>`).join('')+D.ax.map((_,i)=>{const[x,y]=pt(i,10);return`<line x1="${CX}" y1="${CY}" x2="${x}" y2="${y}" stroke="var(--card-border)"/>`}).join('')+`<polygon points="${poly(Z(D.fl))}" fill="none" stroke="var(--warning)" stroke-width="1.5" stroke-dasharray="4 3"/>`;
if(prev&&prev.scores.filter(v=>v!=null).length>=2)s+=`<polyline points="${poly(prev.scores)}" fill="none" stroke="var(--muted-foreground)" stroke-width="1.5" stroke-dasharray="3 3" opacity=".85"/>`;
s+=`<polygon points="${poly(D.ax.map(a=>a.s))}" fill="${col}" fill-opacity=".12" stroke="${col}" stroke-width="2"/>`+D.ax.map((a,i)=>{const[vx,vy]=pt(i,a.s),[ox,oy]=pt(i,10),c=Math.cos((-90+i*(360/N))*Math.PI/180),an=Math.abs(c)<.2?'middle':(c>0?'start':'end'),dc=a.ok?'var(--success)':'var(--error)',ty=oy+(Math.abs(c)<.2?(oy<CY?-6:14):4);return`<circle cx="${vx}" cy="${vy}" r="4" fill="${dc}" stroke="var(--background)" stroke-width="1.5" class="cursor-pointer" data-i="${i}"/><text x="${(ox+c*7).toFixed(1)}" y="${ty.toFixed(1)}" text-anchor="${an}" font-size="11" fill="var(--foreground)" class="cursor-pointer" data-i="${i}">${E(a.l.split(' ')[0])} ${a.s.toFixed(1)}</text>`}).join('');
document.getElementById('rad').innerHTML=s;
const fp=(D.fl*10).toFixed(1);
document.getElementById('tbl').innerHTML=D.ax.map((a,i)=>{
const bc=a.ok?'var(--success)':'var(--error)',tag=a.ok?'PASS':(a.cap?'CAP':'GAP'),pv=prev?prev.scores[i]:null;
let n;
if(prev){const df=pv==null?null:+(a.s-pv).toFixed(1),dc=df==null||df===0?'var(--muted-foreground)':(df>0?'var(--success)':'var(--error)');n=`<span class="w-16 text-right mn text-[var(--muted-foreground)]">${F(pv)}→<b class="text-[var(--foreground)] font-medium">${a.s.toFixed(1)}</b></span><span class="w-10 text-right mn" style="color:${dc}">${df==null?'—':(df>=0?'+':'')+df.toFixed(1)}</span>`}
else n=`<span class="w-9 text-right mn">${a.s.toFixed(1)}</span><span class="w-11 text-right mn" style="color:${bc}">${a.d>=0?'+':''}${a.d.toFixed(1)}</span>`;
const pk=pv!=null?`<span class="absolute top-[-2px] bottom-[-2px] w-[1.5px]" style="left:${(pv*10).toFixed(1)}%;background:var(--muted-foreground)"></span>`:'';
return`<button type="button" data-i="${i}" class="rw ${i===sel?'on':''}"><span class="w-24 shrink-0 text-xs font-medium truncate">${E(a.l)}</span><span class="relative flex-1 h-2 rounded-sm bg-[var(--card-border)]"><span class="block h-full rounded-sm" style="width:${(a.s*10).toFixed(1)}%;background:${bc}"></span>${pk}<span class="absolute top-[-3px] bottom-[-3px] w-[1.5px]" style="left:${fp}%;background:var(--warning)"></span></span>${n}<span class="w-9 text-right mn font-semibold" style="color:${bc}">${tag}</span></button>`}).join('');
document.getElementById('gf').innerHTML=D.gf.length?'<span class="font-semibold">Goldfish:</span> '+D.gf.map(w=>`<span class="mn" style="color:${w.status==='completed'?'var(--success)':'var(--error)'}">${E(w.name)}=${E(w.status)}</span>`).join(' · '):'';
const a=D.ax[sel],pv=prev?prev.scores[sel]:null,capH=a.cap?`<span class="mn text-[var(--error)] ml-2">[${E(a.cr)}]</span>`:'',gt=a.ok?'text-[var(--muted-foreground)]':'text-[var(--error)] font-medium';
const dt=pv!=null?` · Before ${pv.toFixed(1)} → After ${a.s.toFixed(1)} (${a.s-pv>=0?'+':''}${(a.s-pv).toFixed(1)})`:'';
document.getElementById('det').innerHTML=`<div class="flex flex-wrap justify-between gap-2"><span class="font-semibold">${E(a.l)} (${E(a.vi)}) · ${a.s.toFixed(1)}/10${dt}${capH}</span><span class="${gt}">Improve: ${E(a.g)}</span></div><div class="text-[var(--muted-foreground)]">Evidence: ${E(a.ev)}</div>`;
document.querySelectorAll('[data-i]').forEach(el=>el.onclick=()=>{sel=+el.dataset.i;draw()});
}
if(D.hist.length){document.getElementById('cmp-box').innerHTML=`<span>Compare</span><select id="cmp-sel" class="bg-[var(--card)] border border-[var(--card-border)] rounded px-1.5 py-0.5 text-xs">${D.hist.map((h,i)=>`<option value="${i}">${E(h.label)}</option>`).join('')}<option value="-1">Off</option></select>`;document.getElementById('cmp-sel').onchange=e=>{cmp=+e.target.value;draw()}}
draw();
</script></body></html>"""


def render_html(result: dict[str, Any], history: list[dict[str, Any]] | None = None) -> str:
    hist_compact = []
    for h in reversed(history or []):
        if isinstance(h.get("scores"), dict):
            ref = f" ({h['git_ref']})" if h.get("git_ref") else ""
            hist_compact.append({
                "label": f"{h.get('version', 'prev')}{ref}",
                "scores": map_scores(h["scores"], result["axes"]),
            })

    data = {
        "app": result["app"], "ver": result["version"], "ref": result["git_ref"],
        "mode": result["mode"], "v": result["verdict"], "fl": result["floor"],
        "min": result["min_score"], "ok": result["pass_count"], "ax": result["axes"],
        "gf": result.get("goldfish", []), "hist": hist_compact[:10],
    }
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return HTML_TEMPLATE.replace("__DATA__", data_json)


def render_markdown(result: dict[str, Any], history: list[dict[str, Any]] | None = None) -> str:
    headline = (
        "**GO — Sẵn sàng phát hành**"
        if result["verdict"] == "GO"
        else "**NO-GO — Chặn phát hành**"
    )
    prev = history[-1] if history else None
    ref_tag = f" (`{result['git_ref']}`)" if result["git_ref"] else ""
    lines = [
        f"# Release Gate Report — {result['app']} {result['version']}{ref_tag}",
        "",
        f"Mode: `{result['mode']}` ({result['total_axes']} axes)",
        "",
        f"{headline} (`{result['pass_count']}/{result['total_axes']}` đạt sàn `>= {result['floor']:.1f}` | Min: `{result['min_score']:.1f}` | Avg: `{result['avg_score']:.2f}`)",
        "",
        "| Trục | Trước | Sau | Δ | So với sàn | Trạng thái | Bằng chứng | Cần cải thiện |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |",
    ]
    prev_list = map_scores((prev or {}).get("scores"), result["axes"])
    for a, pv in zip(result["axes"], prev_list):
        sign = "+" if a["d"] >= 0 else ""
        if pv is not None:
            diff = round(a["s"] - pv, 1)
            pv_txt = f"`{pv:.1f}`"
            diff_txt = f"`{'+' if diff >= 0 else ''}{diff:.1f}`"
        else:
            pv_txt, diff_txt = "—", "—"
        status = "PASS" if a["ok"] else ("CAPPED" if a["cap"] else "FAIL")
        ev = f"{a['ev']} ({a['cr']})" if a["cap"] else a["ev"]
        lines.append(
            f"| **{a['l']}** ({a['vi']}) | {pv_txt} | `{a['s']:.1f}` | {diff_txt} | `{sign}{a['d']:.1f}` | **{status}** | {ev} | {a['g']} |"
        )

    if result["blockers"]:
        lines.extend(["", "## P0 Blockers (Bắt buộc xử lý trước khi phát hành)"])
        for b in result["blockers"]:
            if b.get("goldfish"):
                lines.append(f"- **{b['axis']}**: {b['reason']}")
            else:
                lines.append(f"- **{b['axis']}** (`{b['score']:.1f}`, thiếu `+{b['needed']:.1f}`): {b['reason']}")

    if result.get("goldfish"):
        lines.extend(["", "## Goldfish Swarm Status", "", "| Worker | Status |", "| :--- | :---: |"])
        for w in result["goldfish"]:
            mark = "OK" if w["status"] == "completed" else "BLOCKER"
            lines.append(f"| `{w['name']}` | **{w['status']}** ({mark}) |")

    if result["screenshots"]:
        lines.extend(["", "## Visual Evidence Screenshots"])
        for shot in result["screenshots"]:
            lines.append(f"- `{shot}`")

    return "\n".join(lines) + "\n"


def _payload(axes_def: list[tuple[str, str, str, str, float]], score: float = 8.5, **extra: Any) -> dict[str, Any]:
    p = {
        "app": "Demo", "version": "v1.0", "git_ref": "abc1234",
        "evidence_flags": {k: True for _, _, _, k, _ in axes_def},
        "axes": {k: {"score": score, "evidence": "verified", "gap": "minor"} for k, _, _, _, _ in axes_def},
    }
    p.update(extra)
    return p


def run_selftest() -> int:
    ax8, ax6 = OCTAGON_AXES, HEXAGON_AXES
    keys8 = [a[0] for a in ax8]
    assert len(ax8) == 8 and [a[0] for a in ax6] == ["reliability", "performance", "visual", "usability", "security", "shipping"]

    # 1. 8-axis GO
    r1 = evaluate_gate(_payload(ax8))
    assert r1["verdict"] == "GO" and r1["pass_count"] == 8 and r1["mode"] == "octagon", r1

    # 2. Anti-averaging NO-GO
    p2 = _payload(ax8, 9.5)
    p2["axes"]["scalability"] = {"score": 7.4, "evidence": "x", "gap": "shard"}
    r2 = evaluate_gate(p2)
    assert r2["verdict"] == "NO-GO" and r2["avg_score"] > 9.0 and len(r2["blockers"]) == 1, r2

    # 3. Missing evidence caps (every axis)
    for key, _, _, flag, cap in ax8:
        p = _payload(ax8)
        p["evidence_flags"][flag] = False
        r = evaluate_gate(p)
        row = next(x for x in r["axes"] if x["k"] == key)
        assert r["verdict"] == "NO-GO" and row["s"] <= cap and row["cap"], (key, row)

    # 4. Hexagon legacy mode
    r4 = evaluate_gate(_payload(ax6), mode="hexagon")
    assert r4["verdict"] == "GO" and r4["pass_count"] == 6 and r4["mode"] == "hexagon", r4
    p4 = _payload(ax6)
    p4["evidence_flags"]["visual_inspected"] = False
    r4b = evaluate_gate(p4, mode="hexagon")
    vis = next(x for x in r4b["axes"] if x["k"] == "visual")
    assert r4b["verdict"] == "NO-GO" and vis["s"] <= 3.0, vis

    # 5. Idle CPU rule (desktop only)
    r5 = evaluate_gate(_payload(ax8, app_type="desktop", idle_cpu_pct=12.5))
    perf = next(x for x in r5["axes"] if x["k"] == "performance")
    assert r5["verdict"] == "NO-GO" and perf["s"] <= 6.5 and "Idle CPU > 10%" in perf["cr"], perf
    r5b = evaluate_gate(_payload(ax8, app_type="desktop", idle_cpu_pct=2.0))
    r5c = evaluate_gate(_payload(ax8, app_type="web", idle_cpu_pct=50.0))
    assert r5b["verdict"] == "GO" and r5c["verdict"] == "GO"

    # 6. Goldfish workers
    r6 = evaluate_gate(_payload(ax8, goldfish_workers={"critic": "completed", "scout": "not run"}))
    assert r6["verdict"] == "NO-GO" and any(b["axis"] == "Goldfish worker scout: not run" for b in r6["blockers"]), r6
    r6b = evaluate_gate(_payload(ax8, goldfish_workers={"critic": "completed"}))
    assert r6b["verdict"] == "GO"
    assert "## Goldfish Swarm Status" in render_markdown(r6)

    # 7. Mixed 6->8 history (+ custom keys) -> HTML/MD, partial points None
    hist = [
        {"version": "v0.9", "git_ref": "a1b2c3d", "scores": {k: 6.5 for k, _, _, _, _ in ax6}},
        {"version": "v1.0-x", "scores": {"visual": 8.0, "usability": 6.0, "shipping": 7.0, "weird": "n/a", "custom": 3}},
        {"version": "v1.1-pre", "git_ref": "e4f5a6b", "scores": {k: 7.2 for k in keys8}},
        {"version": "bad", "scores": "oops"},
    ]
    m = map_scores(hist[1]["scores"], r2["axes"])
    assert m[keys8.index("ux_visual")] == 6.0 and m[keys8.index("observability_shipping")] == 7.0 and m[0] is None, m
    html_out = render_html(r2, hist)
    md_out = render_markdown(r2, hist)
    assert "tailwindcss.min.js" in html_out and "cmp-sel" in html_out and "0 0 368 252" in html_out and len(html_out) < 10500, len(html_out)
    assert "null" in html_out and "NO-GO — Chặn phát hành" in md_out and "Trước | Sau | Δ" in md_out
    html6 = render_html(r4, hist)
    assert render_markdown(r4, hist) and len(html6) < 10500

    # 8. CLI round-trip with history file (exit 0 path)
    with tempfile.TemporaryDirectory() as td:
        hp = pathlib.Path(td) / "h.json"
        hp.write_text(json.dumps(hist), encoding="utf-8")
        prior = load_and_update_history(hp, r1)
        assert len(prior) == 4 and len(json.loads(hp.read_text(encoding="utf-8"))) == 5
        assert render_html(r1, prior) and render_markdown(r1, prior)

    print(f"selftest: octagon/hexagon rules, idle-cpu, goldfish, 6->8 history OK (html {len(html_out)}B)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Octagon 8-Axis (or legacy Hexagon) Release Gate evaluator & radar renderer.")
    parser.add_argument("--input", type=pathlib.Path, help="Input JSON scores file")
    parser.add_argument("--mode", choices=("octagon", "hexagon"), default="octagon", help="octagon=8 axes (default), hexagon=legacy 6 axes")
    parser.add_argument("--history", type=pathlib.Path, help="History JSON path (e.g. .qa/release-gate-history.json)")
    parser.add_argument("--history-readonly", action="store_true", help="Read history for comparison without appending")
    parser.add_argument("--floor", type=float, default=None, help="Override floor threshold (default 7.5)")
    parser.add_argument("--git-ref", type=str, default=None, help="Git tag/commit metadata (e.g. v1.2@abc1234)")
    parser.add_argument("--out-html", type=pathlib.Path, help="Write compact generative_ui HTML")
    parser.add_argument("--print-html", action="store_true", help="Print compact HTML directly to stdout")
    parser.add_argument("--out-md", type=pathlib.Path, help="Write Markdown release report")
    parser.add_argument("--selftest", action="store_true", help="Run built-in verification suite")
    args = parser.parse_args()

    if args.selftest:
        return run_selftest()
    if not args.input:
        parser.error("--input is required unless --selftest is set")

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    result = evaluate_gate(payload, args.floor, args.git_ref, args.mode)
    prior = load_and_update_history(args.history, result, readonly=args.history_readonly)

    html_str = render_html(result, prior) if (args.out_html or args.print_html) else ""
    if args.out_html:
        args.out_html.parent.mkdir(parents=True, exist_ok=True)
        args.out_html.write_text(html_str, encoding="utf-8")
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(render_markdown(result, prior), encoding="utf-8")

    if args.print_html:
        print(html_str)
    else:
        print(json.dumps({
            "mode": result["mode"],
            "verdict": result["verdict"],
            "pass_count": result["pass_count"],
            "min_score": result["min_score"],
            "avg_score": result["avg_score"],
            "floor": result["floor"],
            "history_entries": len(prior),
            "blockers": result["blockers"],
        }, ensure_ascii=False))
    return 0 if result["verdict"] == "GO" else 2


if __name__ == "__main__":
    sys.exit(main())
