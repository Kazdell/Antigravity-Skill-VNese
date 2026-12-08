#!/usr/bin/env python3
"""Static UI slop & Hard Floor checker for the anti-slop-design skill.

Zero third-party dependencies. Scans frontend source files and reports
deterministic violations in `file:line` format.

Usage:
    python slop-check.py <path> [--strict] [--exclude DIR]
    python slop-check.py --selftest
"""

import argparse
import os
import re
import sys

TARGET_EXTS = {".html", ".css", ".scss", ".tsx", ".jsx", ".vue", ".svelte"}
DEFAULT_IGNORE_DIRS = {
    "node_modules", "dist", "build", ".next", ".angular", ".nuxt",
    ".git", ".venv", "venv", "target", "obj", "bin", "coverage",
}
TOKEN_FILE_HINTS = ("token", "variable", "theme", "palette")

RE_TRANSITION_ALL = re.compile(r"transition\s*:\s*all\b|\btransition-all\b")
RE_LAYOUT_ANIM = re.compile(r"transition\s*:[^;{}]*\b(width|height|top|left|right|bottom)\b")
RE_100VW = re.compile(r"\b100vw\b|\bw-screen\b")
RE_OUTLINE_NONE = re.compile(r"outline\s*:\s*(?:none|0)\b|\boutline-none\b")
RE_FOCUS_REPLACE = re.compile(r"focus-visible|focus:|ring-")
RE_DIV_CLICK = re.compile(r"<(?:div|span)\b[^>]*(?:onClick|\(click\)|@click)\s*=")
RE_IMG_TAG = re.compile(r"<img\b([^>]*)>", re.IGNORECASE)
RE_IMG_SIZE = re.compile(r"\b(?:width|height|aspect-ratio|fill)\b|aspect-\[|w-\d+|h-\d+|size-\d+")
RE_CSS_VAR_DECL = re.compile(r"--[A-Za-z0-9_-]+\s*:")
RE_HEX = re.compile(r"#[0-9A-Fa-f]{3,8}\b")
RE_PASTE_BLOCK = re.compile(r"onPaste\s*=\s*\{[^}]*preventDefault|\(paste\)\s*=\s*['\"][^'\"]*preventDefault|@paste\.prevent", re.IGNORECASE)
RE_GRADIENT_TEXT = re.compile(r"\bbg-clip-text\b[^\"'`\n]*\btext-transparent\b|\btext-transparent\b[^\"'`\n]*\bbg-clip-text\b|-webkit-background-clip\s*:\s*text")
RE_TARGET_BLANK = re.compile(r"<a\b[^>]*target\s*=\s*['\"]_blank['\"][^>]*>", re.IGNORECASE)
RE_REL_SAFE = re.compile(r"\brel\s*=\s*['\"][^'\"]*(?:noopener|noreferrer)", re.IGNORECASE)
RE_EASE_IN_ONLY = re.compile(r"(?:transition|animation)[^;{}]*\bease-in\b(?!-out)|\b(?<![\w-])ease-in(?![\w-])")
RE_FAKE_DATA = re.compile(r"\b(?:Lorem\s+ipsum|John\s+Doe|Jane\s+Doe)\b", re.IGNORECASE)


def scan_lines(path, lines, strict=False):
    """Scan lines of one file and return list of (line_no, severity, code, msg)."""
    findings = []
    ext = os.path.splitext(path)[1].lower()
    lower_name = os.path.basename(path).lower()
    is_token_file = any(hint in lower_name for hint in TOKEN_FILE_HINTS)
    has_focus_visible = any("focus-visible" in ln for ln in lines)

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith(("//", "/*", "*", "<!--")):
            continue

        if RE_TRANSITION_ALL.search(line):
            findings.append((idx, "FAIL", "SLOP-TRANSITION-ALL", "Avoid transition: all; animate transform/opacity only"))

        if RE_100VW.search(line):
            findings.append((idx, "FAIL", "SLOP-100VW", "Avoid 100vw / w-screen (risk of horizontal overflow); use 100% + overflow-x: clip"))

        if RE_DIV_CLICK.search(line):
            findings.append((idx, "FAIL", "SLOP-DIV-CLICK", "Interactive <div>/<span> detected; use native <button type='button'> or <a href>"))

        if RE_PASTE_BLOCK.search(line):
            findings.append((idx, "FAIL", "SLOP-PASTE-BLOCK", "Blocking paste on inputs breaks UX and password managers; remove preventDefault on paste"))

        if RE_LAYOUT_ANIM.search(line):
            findings.append((idx, "WARN", "SLOP-LAYOUT-ANIM", "Animating layout property (width/height/top/left); prefer transform/opacity"))

        if RE_OUTLINE_NONE.search(line) and not (RE_FOCUS_REPLACE.search(line) or has_focus_visible):
            findings.append((idx, "WARN", "SLOP-OUTLINE-NONE", "outline: none/0 without visible :focus-visible replacement in file"))

        if RE_GRADIENT_TEXT.search(line):
            findings.append((idx, "WARN", "SLOP-GRADIENT-TEXT", "Gradient text (AI-slop tell); prefer solid high-contrast ink token"))

        if RE_EASE_IN_ONLY.search(line):
            findings.append((idx, "WARN", "SLOP-EASE-IN", "Avoid ease-in on UI entrances (delays first frame); prefer ease-out cubic-bezier(0.23, 1, 0.32, 1)"))

        if RE_FAKE_DATA.search(line):
            findings.append((idx, "WARN", "SLOP-FAKE-DATA", "Placeholder copy/person detected (Lorem ipsum / John Doe); use realistic domain data or [REAL DATA]"))

        for m in RE_TARGET_BLANK.finditer(line):
            if not RE_REL_SAFE.search(m.group(0)):
                findings.append((idx, "WARN", "SLOP-TARGET-BLANK", "target='_blank' link missing rel='noopener noreferrer'"))

        for m in RE_IMG_TAG.finditer(line):
            attrs = m.group(1)
            if not RE_IMG_SIZE.search(attrs):
                findings.append((idx, "WARN", "SLOP-IMG-CLS", "<img> missing width/height/aspect-ratio (CLS risk)"))

        if strict and ext in {".css", ".scss"} and not is_token_file:
            if not RE_CSS_VAR_DECL.search(line) and RE_HEX.search(line):
                findings.append((idx, "WARN", "SLOP-HEX-LITERAL", "Hardcoded hex literal in stylesheet; prefer CSS/SCSS design tokens"))

    return findings


def collect_files(target, extra_excludes):
    """Yield source file paths under target while skipping build/vendor dirs."""
    if os.path.isfile(target):
        if os.path.splitext(target)[1].lower() in TARGET_EXTS:
            yield target
        return

    ignores = DEFAULT_IGNORE_DIRS | set(extra_excludes)
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in ignores]
        for fname in sorted(files):
            if os.path.splitext(fname)[1].lower() in TARGET_EXTS:
                yield os.path.join(root, fname)


def selftest():
    """Verify deterministic rule detection on an in-memory fixture."""
    bad_sample = [
        ".card { transition: all 0.2s ease-in; width: 100vw; }",
        ".btn:focus { outline: none; color: #ff00aa; }",
        "<div onClick={() => save()}>John Doe</div>",
        "<img src='/hero.png' alt='Hero' />",
        "<input onPaste={(e) => e.preventDefault()} />",
        "<h1 className='bg-clip-text text-transparent'>Lorem ipsum</h1>",
        "<a href='https://example.com' target='_blank'>Docs</a>",
    ]
    bad_codes = {code for _, _, code, _ in scan_lines("src/DemoCard.tsx", bad_sample, strict=False)}
    expected_bad = {
        "SLOP-TRANSITION-ALL", "SLOP-100VW", "SLOP-OUTLINE-NONE", "SLOP-DIV-CLICK",
        "SLOP-IMG-CLS", "SLOP-PASTE-BLOCK", "SLOP-GRADIENT-TEXT", "SLOP-TARGET-BLANK",
        "SLOP-EASE-IN", "SLOP-FAKE-DATA",
    }
    if not expected_bad.issubset(bad_codes):
        print(f"selftest: missing codes {sorted(expected_bad - bad_codes)}")
        return 1

    css_sample = [".box { color: #123456; }", ":root { --ink: #123456; }"]
    css_codes = [(ln, code) for ln, _, code, _ in scan_lines("src/card.css", css_sample, strict=True)]
    if css_codes != [(1, "SLOP-HEX-LITERAL")]:
        print(f"selftest: unexpected strict CSS result {css_codes}")
        return 1

    clean_sample = [
        ".card { transition: transform 180ms cubic-bezier(0.23, 1, 0.32, 1); }",
        ".btn:focus-visible { outline: 2px solid var(--focus-ring); }",
        "<button type='button' onClick={save}>Save Order</button>",
        "<img src='/hero.png' alt='Hero' width={800} height={450} />",
        "<a href='https://example.com' target='_blank' rel='noopener noreferrer'>Docs</a>",
    ]
    clean_findings = scan_lines("src/CleanCard.tsx", clean_sample, strict=True)
    if clean_findings:
        print(f"selftest: expected 0 findings on clean sample, got {clean_findings}")
        return 1

    print("selftest: all 12 slop-check rules OK")
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description="Static Hard Floor checker for anti-slop-design")
    parser.add_argument("target", nargs="?", help="File or directory to scan")
    parser.add_argument("--strict", action="store_true", help="Also warn on literal hex colors in CSS/SCSS outside token files")
    parser.add_argument("--exclude", action="append", default=[], help="Extra directory name to exclude (repeatable)")
    parser.add_argument("--selftest", action="store_true", help="Run built-in rule self-tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()
    if not args.target:
        parser.print_help()
        return 2
    if not os.path.exists(args.target):
        print(f"error: path not found: {args.target}")
        return 2

    fail_count = 0
    warn_count = 0
    scanned = 0
    for fpath in collect_files(args.target, args.exclude):
        scanned += 1
        try:
            with open(fpath, encoding="utf-8", errors="replace") as handle:
                lines = handle.read().splitlines()
        except OSError as exc:
            print(f"{fpath}:1 [WARN] SLOP-READ-ERR: {exc}")
            continue

        for ln, sev, code, msg in scan_lines(fpath, lines, strict=args.strict):
            print(f"{fpath}:{ln} [{sev}] {code}: {msg}")
            if sev == "FAIL":
                fail_count += 1
            else:
                warn_count += 1

    print(f"summary: scanned={scanned} fail={fail_count} warn={warn_count}")
    return 1 if fail_count > 0 else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
