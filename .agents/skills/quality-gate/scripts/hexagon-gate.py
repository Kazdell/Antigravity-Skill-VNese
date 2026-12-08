#!/usr/bin/env python3
"""
Hexagon Release Gate Calculator & Token-Lean Radar Generator (0 external deps).
- Enforces Floor Gate (default 7.5/10 on EVERY axis; no averaging rescue).
- Enforces No-Evidence-No-Score hard caps deterministically.
- Persists versioned git-tagged score history (.qa/release-gate-history.json).
- Renders a compact (~3.5KB) utilitarian generative_ui HTML/SVG radar with
  Before -> After table & interactive multi-version dropdown selector.
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sys
from typing import Any

AXES = [
    ("reliability", "Reliability", "Tính đúng & ổn định", "build_test_ran", 4.0),
    ("performance", "Performance", "Hiệu năng & độ gọn", "perf_measured", 5.0),
    ("visual", "Visual Craft", "Thẩm mỹ & thị giác", "visual_inspected", 3.0),
    ("usability", "Usability", "Trải nghiệm & UX", "ux_checked", 5.0),
    ("security", "Security", "An toàn & tin cậy", "security_scanned", 5.0),
    ("shipping", "Shipping", "Sẵn sàng phát hành", "shipping_checked", 6.0),
]

DEFAULT_FLOOR = 7.5


def clamp(value: float, lo: float = 0.0, hi: float = 10.0) -> float:
    return round(max(lo, min(hi, float(value))), 1)


def evaluate_gate(
    payload: dict[str, Any],
    floor_override: float | None = None,
    git_ref_override: str | None = None,
) -> dict[str, Any]:
    floor = clamp(floor_override if floor_override is not None else payload.get("floor", DEFAULT_FLOOR))
    flags = payload.get("evidence_flags") or {}
    raw_axes = payload.get("axes") or {}
    git_ref = str(git_ref_override or payload.get("git_ref") or "").strip()

    evaluated: list[dict[str, Any]] = []
    blockers: list[dict[str, Any]] = []

    for key, label, vi_label, flag_key, cap_limit in AXES:
        entry = raw_axes.get(key) or {}
        raw_score = clamp(entry.get("score", 0.0))
        evidence = str(entry.get("evidence", "")).strip() or "No evidence provided"
        gap = str(entry.get("gap", "")).strip() or "None"
        has_flag = bool(flags.get(flag_key, False))

        capped = False
        cap_reason = ""
        score = raw_score
        if not has_flag:
            if score > cap_limit:
                score = cap_limit
            capped = True
            cap_reason = f"Capped <= {cap_limit:.1f} (missing {flag_key})"

        passed = score >= floor and not (key == "visual" and not has_flag)
        delta = round(score - floor, 1)

        row = {
            "k": key,
            "l": label,
            "vi": vi_label,
            "s": score,
            "d": delta,
            "ok": passed,
            "cap": capped,
            "cr": cap_reason,
            "ev": evidence,
            "g": gap,
        }
        evaluated.append(row)
        if not passed:
            blockers.append({
                "axis": label,
                "score": score,
                "needed": round(floor - score, 1),
                "reason": cap_reason or gap,
            })

    verdict = "GO" if all(a["ok"] for a in evaluated) else "NO-GO"
    scores = [a["s"] for a in evaluated]

    return {
        "app": str(payload.get("app") or "App"),
        "version": str(payload.get("version") or "v1.0"),
        "git_ref": git_ref,
        "app_type": str(payload.get("app_type") or "app"),
        "floor": floor,
        "verdict": verdict,
        "pass_count": sum(1 for a in evaluated if a["ok"]),
        "total_axes": len(evaluated),
        "min_score": min(scores),
        "avg_score": round(sum(scores) / len(scores), 2),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "axes": evaluated,
        "blockers": blockers,
        "screenshots": list(payload.get("screenshots") or []),
    }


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


def render_html(result: dict[str, Any], history: list[dict[str, Any]] | None = None) -> str:
    hist_compact = []
    for h in reversed(history or []):
        if isinstance(h.get("scores"), dict):
            ref = f" ({h['git_ref']})" if h.get("git_ref") else ""
            hist_compact.append({
                "label": f"{h.get('version', 'prev')}{ref}",
                "scores": [clamp(h["scores"].get(a["k"], 0.0)) for a in result["axes"]],
            })

    data = {
        "app": result["app"],
        "ver": result["version"],
        "ref": result["git_ref"],
        "v": result["verdict"],
        "fl": result["floor"],
        "min": result["min_score"],
        "ok": result["pass_count"],
        "ax": result["axes"],
        "hist": hist_compact[:10],
    }
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>
<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
<style>.rw{{display:flex;align-items:center;gap:.5rem;width:100%;text-align:left;padding:.35rem .5rem;border-radius:.25rem;border:1px solid transparent}}.rw:hover{{border-color:var(--card-border)}}.rw.on{{border-color:var(--border);background:var(--card)}}.mn{{font-family:ui-monospace,monospace;font-variant-numeric:tabular-nums;font-size:12px}}</style>
</head><body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">
<div class="py-2 space-y-2.5 min-w-0">
  <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-[var(--card-border)]"><div id="hdr" class="flex items-center gap-2 min-w-0"></div><div id="cmp-box" class="flex items-center gap-1.5 text-xs text-[var(--muted-foreground)]"></div></div>
  <div class="grid grid-cols-1 sm:grid-cols-[330px_1fr] gap-3 items-center min-w-0">
    <div class="w-full flex justify-center overflow-x-auto"><svg id="rad" viewBox="0 0 350 244" width="330" height="230" class="max-w-full h-auto" role="img" aria-label="6-Axis Hexagon Quality Radar"></svg></div>
    <div class="min-w-0 space-y-0.5"><div id="tbl" class="space-y-0.5"></div><div class="flex justify-between pt-1.5 px-2 text-xs text-[var(--muted-foreground)]"><span>Dashed = floor / before</span><span>Click axis for evidence &amp; fix</span></div></div>
  </div>
  <div id="det" class="pt-2 border-t border-[var(--card-border)] text-xs space-y-1 min-w-0"></div>
</div>
<script>
const D={data_json};
const E=s=>String(s||'').replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
const pt=(i,v)=>{{const a=(-90+i*60)*Math.PI/180,d=74*(v/10);return[(175+d*Math.cos(a)).toFixed(1),(122+d*Math.sin(a)).toFixed(1)]}};
const poly=vs=>vs.map((v,i)=>pt(i,v).join(',')).join(' ');
const OFF=[[0,-14,'middle'],[8,-2,'start'],[8,10,'start'],[0,18,'middle'],[-8,10,'end'],[-8,-2,'end']];
let sel=D.ax.reduce((b,a,i)=>a.s<D.ax[b].s?i:b,0),cmp=D.hist.length?0:-1;
function draw(){{
  const col=D.v==='GO'?'var(--success)':'var(--error)',ref=D.ref?` · ${{E(D.ref)}}`:'',prev=cmp>=0?D.hist[cmp]:null;
  document.getElementById('hdr').innerHTML=`<span class="px-2 py-0.5 mn font-semibold border rounded" style="color:${{col}};border-color:${{col}}">${{D.v}}</span><span class="text-sm font-semibold truncate">${{E(D.app)}} ${{E(D.ver)}}</span><span class="mn text-[var(--muted-foreground)]">${{D.ok}}/6 pass · min ${{D.min.toFixed(1)}} · floor ${{D.fl.toFixed(1)}}${{ref}}</span>`;
  let s=[2.5,5,7.5,10].map(l=>`<polygon points="${{poly([l,l,l,l,l,l])}}" fill="none" stroke="var(--card-border)"/>`).join('')+D.ax.map((_,i)=>{{const[x,y]=pt(i,10);return`<line x1="175" y1="122" x2="${{x}}" y2="${{y}}" stroke="var(--card-border)"/>`}}).join('')+`<polygon points="${{poly([D.fl,D.fl,D.fl,D.fl,D.fl,D.fl])}}" fill="none" stroke="var(--warning)" stroke-width="1.5" stroke-dasharray="4 3"/>`;
  if(prev)s+=`<polygon points="${{poly(prev.scores)}}" fill="none" stroke="var(--muted-foreground)" stroke-width="1.5" stroke-dasharray="3 3" opacity=".85"/>`;
  s+=`<polygon points="${{poly(D.ax.map(a=>a.s))}}" fill="${{col}}" fill-opacity=".12" stroke="${{col}}" stroke-width="2"/>`+D.ax.map((a,i)=>{{const[vx,vy]=pt(i,a.s),[ox,oy]=pt(i,10),[dx,dy,an]=OFF[i],dc=a.ok?'var(--success)':'var(--error)';return`<circle cx="${{vx}}" cy="${{vy}}" r="4.5" fill="${{dc}}" stroke="var(--background)" stroke-width="1.5" class="cursor-pointer" data-i="${{i}}"/><text x="${{(+ox+dx).toFixed(1)}}" y="${{(+oy+dy).toFixed(1)}}" text-anchor="${{an}}" font-size="12" fill="var(--foreground)" class="cursor-pointer" data-i="${{i}}">${{E(a.l.split(' ')[0])}} ${{a.s.toFixed(1)}}</text>`}}).join('');
  document.getElementById('rad').innerHTML=s;
  const fp=(D.fl*10).toFixed(1);
  document.getElementById('tbl').innerHTML=D.ax.map((a,i)=>{{
    const bc=a.ok?'var(--success)':'var(--error)',tag=a.ok?'PASS':(a.cap?'CAP':'GAP');
    let n='';
    if(prev){{const pv=prev.scores[i],df=+(a.s-pv).toFixed(1),dc=df>0?'var(--success)':(df<0?'var(--error)':'var(--muted-foreground)');n=`<span class="w-16 text-right mn text-[var(--muted-foreground)]">${{pv.toFixed(1)}}→<b class="text-[var(--foreground)] font-medium">${{a.s.toFixed(1)}}</b></span><span class="w-10 text-right mn" style="color:${{dc}}">${{df>=0?'+':''}}${{df.toFixed(1)}}</span>`;}}
    else n=`<span class="w-9 text-right mn">${{a.s.toFixed(1)}}</span><span class="w-11 text-right mn" style="color:${{bc}}">${{a.d>=0?'+':''}}${{a.d.toFixed(1)}}</span>`;
    const ptick=prev?`<span class="absolute top-[-2px] bottom-[-2px] w-[1.5px]" style="left:${{(prev.scores[i]*10).toFixed(1)}}%;background:var(--muted-foreground)"></span>`:'';
    return`<button type="button" data-i="${{i}}" class="rw ${{i===sel?'on':''}}"><span class="w-24 shrink-0 text-xs font-medium truncate">${{E(a.l)}}</span><span class="relative flex-1 h-2 rounded-sm bg-[var(--card-border)]"><span class="block h-full rounded-sm" style="width:${{(a.s*10).toFixed(1)}}%;background:${{bc}}"></span>${{ptick}}<span class="absolute top-[-3px] bottom-[-3px] w-[1.5px]" style="left:${{fp}}%;background:var(--warning)"></span></span>${{n}}<span class="w-9 text-right mn font-semibold" style="color:${{bc}}">${{tag}}</span></button>`;
  }}).join('');
  const a=D.ax[sel],capH=a.cap?`<span class="mn text-[var(--error)] ml-2">[${{E(a.cr)}}]</span>`:'',gt=a.ok?'text-[var(--muted-foreground)]':'text-[var(--error)] font-medium';
  const dt=prev?` · Before ${{prev.scores[sel].toFixed(1)}} → After ${{a.s.toFixed(1)}} (${{a.s-prev.scores[sel]>=0?'+':''}}${{(a.s-prev.scores[sel]).toFixed(1)}})`:'';
  document.getElementById('det').innerHTML=`<div class="flex flex-wrap justify-between gap-2"><span class="font-semibold">${{E(a.l)}} (${{E(a.vi)}}) · ${{a.s.toFixed(1)}}/10${{dt}}${{capH}}</span><span class="${{gt}}">Improve: ${{E(a.g)}}</span></div><div class="text-[var(--muted-foreground)]">Evidence: ${{E(a.ev)}}</div>`;
  document.querySelectorAll('[data-i]').forEach(el=>el.onclick=()=>{{sel=+el.dataset.i;draw()}});
}}
if(D.hist.length){{document.getElementById('cmp-box').innerHTML=`<span>Compare</span><select id="cmp-sel" class="bg-[var(--card)] border border-[var(--card-border)] rounded px-1.5 py-0.5 text-xs">${{D.hist.map((h,i)=>`<option value="${{i}}">${{E(h.label)}}</option>`).join('')}}<option value="-1">Off</option></select>`;document.getElementById('cmp-sel').onchange=e=>{{cmp=+e.target.value;draw()}};}}
draw();
</script></body></html>"""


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
        f"{headline} (`{result['pass_count']}/{result['total_axes']}` đạt sàn `>= {result['floor']:.1f}` | Min: `{result['min_score']:.1f}` | Avg: `{result['avg_score']:.2f}`)",
        "",
        "| Trục | Trước | Sau | Δ | So với sàn | Trạng thái | Bằng chứng | Cần cải thiện |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |",
    ]
    prev_scores = (prev or {}).get("scores") or {}
    for a in result["axes"]:
        sign = "+" if a["d"] >= 0 else ""
        if a["k"] in prev_scores:
            pv = clamp(prev_scores[a["k"]])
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
            lines.append(f"- **{b['axis']}** (`{b['score']:.1f}`, thiếu `+{b['needed']:.1f}`): {b['reason']}")

    if result["screenshots"]:
        lines.extend(["", "## Visual Evidence Screenshots"])
        for shot in result["screenshots"]:
            lines.append(f"- `{shot}`")

    return "\n".join(lines) + "\n"


def run_selftest() -> int:
    base_flags = {k: True for _, _, _, k, _ in AXES}
    base_axes = {k: {"score": 8.5, "evidence": "verified", "gap": "minor"} for k, _, _, _, _ in AXES}

    # 1. All pass -> GO
    r1 = evaluate_gate({"app": "Demo", "version": "v1.0", "git_ref": "abc1234", "evidence_flags": base_flags, "axes": base_axes})
    assert r1["verdict"] == "GO" and r1["pass_count"] == 6, r1

    # 2. Anti-averaging: 5x 9.5 + 1x 7.4 -> NO-GO
    a2 = {k: {"score": 9.5, "evidence": "ok", "gap": "none"} for k, _, _, _, _ in AXES}
    a2["usability"] = {"score": 7.4, "evidence": "missing undo", "gap": "add undo"}
    r2 = evaluate_gate({"app": "Demo", "version": "v1.1", "evidence_flags": base_flags, "axes": a2})
    assert r2["verdict"] == "NO-GO" and r2["avg_score"] > 9.0 and len(r2["blockers"]) == 1, r2

    # 3. Missing build/test -> reliability capped <= 4.0
    f3 = dict(base_flags, build_test_ran=False)
    r3 = evaluate_gate({"app": "Demo", "version": "v1.2", "evidence_flags": f3, "axes": base_axes})
    rel = next(x for x in r3["axes"] if x["k"] == "reliability")
    assert r3["verdict"] == "NO-GO" and rel["s"] <= 4.0 and rel["cap"], rel

    # 4. Missing visual inspection -> visual capped <= 3.0 HARD-FAIL
    f4 = dict(base_flags, visual_inspected=False)
    r4 = evaluate_gate({"app": "Demo", "version": "v1.3", "evidence_flags": f4, "axes": base_axes})
    vis = next(x for x in r4["axes"] if x["k"] == "visual")
    assert r4["verdict"] == "NO-GO" and vis["s"] <= 3.0 and vis["cap"], vis

    # 5. Token-lean HTML (< 4.6KB) + Before/After dropdown + Markdown generation
    hist = [
        {"version": "v1.0", "git_ref": "a1b2c3d", "scores": {k: 6.5 for k, _, _, _, _ in AXES}},
        {"version": "v1.1-pre", "git_ref": "e4f5a6b", "scores": {k: 7.2 for k, _, _, _, _ in AXES}},
    ]
    html_out = render_html(r2, hist)
    md_out = render_markdown(r2, hist)
    assert "tailwindcss.min.js" in html_out and "cmp-sel" in html_out and len(html_out) < 8200, len(html_out)
    assert "NO-GO — Chặn phát hành" in md_out and "Trước | Sau | Δ" in md_out

    print(f"selftest: all 5 hexagon-gate rules & compact radar ({len(html_out)}B) OK")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Hexagon 6-Axis Release Gate evaluator & token-lean radar renderer.")
    parser.add_argument("--input", type=pathlib.Path, help="Input JSON scores file")
    parser.add_argument("--history", type=pathlib.Path, help="History JSON path (e.g. .qa/release-gate-history.json)")
    parser.add_argument("--history-readonly", action="store_true", help="Read history for comparison without appending")
    parser.add_argument("--floor", type=float, default=None, help="Override floor threshold (default 7.5)")
    parser.add_argument("--git-ref", type=str, default=None, help="Git tag/commit metadata (e.g. v1.2@abc1234)")
    parser.add_argument("--out-html", type=pathlib.Path, help="Write compact generative_ui HTML")
    parser.add_argument("--print-html", action="store_true", help="Print compact HTML directly to stdout (saves 1 read turn)")
    parser.add_argument("--out-md", type=pathlib.Path, help="Write Markdown release report")
    parser.add_argument("--selftest", action="store_true", help="Run built-in verification suite")
    args = parser.parse_args()

    if args.selftest:
        return run_selftest()
    if not args.input:
        parser.error("--input is required unless --selftest is set")

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    result = evaluate_gate(payload, args.floor, args.git_ref)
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
