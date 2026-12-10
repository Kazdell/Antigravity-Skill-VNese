#!/usr/bin/env python3
"""Static linter for Antigravity .agents/ skills, rules, indexes, and hooks.

Zero external dependencies. Run with `python -B` to avoid creating __pycache__.
Usage:
    python -B skill_lint.py [.agents]
    python -B skill_lint.py --selftest
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

UTF8_BOM = b"\xef\xbb\xbf"
MAX_SKILL_LINES = 200
MAX_DESC_CHARS = 125
MAX_RULE_BYTES = 24_000
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEADER_COUNTS_RE = re.compile(
    r"\((\d+)\s+Skills\s*[·|]\s*(\d+)\s+Rules\s*[·|]\s*(\d+)\s+Hooks",
    re.IGNORECASE,
)


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str | None]:
    """Parse minimal YAML frontmatter (name, description) without external deps."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "missing opening '---' YAML frontmatter"
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, "missing closing '---' YAML frontmatter"

    data: dict[str, str] = {}
    i = 1
    while i < end_idx:
        raw = lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if not match:
            i += 1
            continue
        key, val = match.group(1), match.group(2).strip()
        if val in (">-", ">", "|-", "|"):
            block: list[str] = []
            i += 1
            while i < end_idx and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                if lines[i].strip():
                    block.append(lines[i].strip())
                i += 1
            data[key] = " ".join(block)
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        data[key] = val
        i += 1
    return data, None


def extract_indexed_skills(index_text: str) -> set[str]:
    """Extract skill names from TIER bullet lists in SKILL_INDEX.md."""
    skills: set[str] = set()
    in_tier = False
    for line in index_text.splitlines():
        s = line.strip()
        if s.startswith("## "):
            in_tier = s.upper().startswith("## TIER")
            continue
        if not in_tier or not s.startswith("- "):
            continue
        head = s.split("—", 1)[0]
        if head == s and " - " in s:
            head = s.split(" - ", 1)[0]
        for token in re.findall(r"`([A-Za-z0-9_-]+)`", head):
            skills.add(token)
    return skills


def check_no_bom(path: Path, root: Path, errors: list[str]) -> bytes | None:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        errors.append(f"READ: {path.relative_to(root)} ({exc})")
        return None
    if raw.startswith(UTF8_BOM):
        errors.append(f"BOM: {path.relative_to(root)} has UTF-8 BOM (must be UTF-8 without BOM)")
        raw = raw[len(UTF8_BOM) :]
    return raw


def lint_agents_dir(root: Path) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    stats = {"skills": 0, "rules": 0, "hooks": 0}

    if not root.is_dir():
        return [f"ROOT: directory not found: {root}"], warnings, stats

    # 1. Bytecode / __pycache__ hygiene
    for item in root.rglob("*"):
        if item.is_dir() and item.name == "__pycache__":
            errors.append(f"BYTECODE: remove {item.relative_to(root)} (run Python with -B)")
        elif item.is_file() and item.suffix in (".pyc", ".pyo", ".pyd"):
            errors.append(f"BYTECODE: remove {item.relative_to(root)}")

    # 2. Skills check
    skills_dir = root / "skills"
    actual_skills: set[str] = set()
    if skills_dir.is_dir():
        for entry in sorted(skills_dir.iterdir()):
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            actual_skills.add(entry.name)
            skill_md = entry / "SKILL.md"
            if not skill_md.is_file():
                errors.append(f"SKILL: {entry.relative_to(root)} missing SKILL.md")
                continue
            raw = check_no_bom(skill_md, root, errors)
            if raw is None:
                continue
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                errors.append(f"UTF8: {skill_md.relative_to(root)} invalid UTF-8 ({exc})")
                continue

            line_count = len(text.splitlines())
            if line_count > MAX_SKILL_LINES:
                errors.append(
                    f"BLOAT: {skill_md.relative_to(root)} has {line_count} lines (max {MAX_SKILL_LINES}; split to references/)"
                )

            fm, fm_err = parse_frontmatter(text)
            if fm_err or fm is None:
                errors.append(f"FRONTMATTER: {skill_md.relative_to(root)} {fm_err}")
                continue

            name = fm.get("name", "").strip()
            desc = fm.get("description", "").strip()
            if not name:
                errors.append(f"FRONTMATTER: {skill_md.relative_to(root)} missing required 'name'")
            else:
                if name != entry.name:
                    errors.append(
                        f"NAME_MISMATCH: {skill_md.relative_to(root)} name='{name}' != dir='{entry.name}'"
                    )
                if not KEBAB_RE.match(name):
                    warnings.append(
                        f"NAME_STYLE: {skill_md.relative_to(root)} name='{name}' is not lowercase kebab-case"
                    )
            if not desc:
                errors.append(f"FRONTMATTER: {skill_md.relative_to(root)} missing required 'description'")
            elif len(desc) > MAX_DESC_CHARS:
                errors.append(
                    f"DESC_LEN: {skill_md.relative_to(root)} description is {len(desc)} chars (max {MAX_DESC_CHARS})"
                )

            # Check references/*.md BOM hygiene
            refs_dir = entry / "references"
            if refs_dir.is_dir():
                for ref_file in sorted(refs_dir.rglob("*.md")):
                    check_no_bom(ref_file, root, errors)

    stats["skills"] = len(actual_skills)

    # 3. Rules check
    rules_dir = root / "rules"
    if rules_dir.is_dir():
        for rule_file in sorted(rules_dir.iterdir()):
            if not rule_file.is_file():
                continue
            stats["rules"] += 1
            raw = check_no_bom(rule_file, root, errors)
            if raw is None:
                continue
            if len(raw) > MAX_RULE_BYTES:
                errors.append(
                    f"RULE_SIZE: {rule_file.relative_to(root)} is {len(raw)} bytes (max {MAX_RULE_BYTES})"
                )

    # 4. Hooks check
    hooks_dir = root / "hooks"
    if hooks_dir.is_dir():
        for hook_file in sorted(hooks_dir.iterdir()):
            if not hook_file.is_file():
                continue
            stats["hooks"] += 1
            check_no_bom(hook_file, root, errors)

    hooks_json = root / "hooks.json"
    if hooks_json.is_file():
        raw = check_no_bom(hooks_json, root, errors)
        if raw is not None:
            try:
                json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                errors.append(f"HOOKS_JSON: {hooks_json.relative_to(root)} invalid JSON ({exc})")

    # 5. SKILL_INDEX.md drift & header count check
    index_md = skills_dir / "SKILL_INDEX.md"
    if index_md.is_file():
        raw = check_no_bom(index_md, root, errors)
        if raw is not None:
            idx_text = raw.decode("utf-8", errors="replace")
            indexed = extract_indexed_skills(idx_text)
            missing_from_index = sorted(actual_skills - indexed)
            orphan_in_index = sorted(indexed - actual_skills)
            for name in missing_from_index:
                errors.append(f"INDEX_DRIFT: skill '{name}' exists on disk but is missing from SKILL_INDEX.md")
            for name in orphan_in_index:
                errors.append(f"INDEX_DRIFT: skill '{name}' is listed in SKILL_INDEX.md but folder does not exist")

            header_line = idx_text.splitlines()[0] if idx_text else ""
            hm = HEADER_COUNTS_RE.search(header_line)
            if hm:
                exp_s, exp_r, exp_h = int(hm.group(1)), int(hm.group(2)), int(hm.group(3))
                if exp_s != stats["skills"]:
                    errors.append(f"INDEX_COUNT: header says {exp_s} Skills, found {stats['skills']}")
                if rules_dir.is_dir() and exp_r != stats["rules"]:
                    errors.append(f"INDEX_COUNT: header says {exp_r} Rules, found {stats['rules']}")
                if hooks_dir.is_dir() and exp_h != stats["hooks"]:
                    errors.append(f"INDEX_COUNT: header says {exp_h} Hooks, found {stats['hooks']}")

    return errors, warnings, stats


def run_selftest() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / ".agents"
        (base / "skills" / "demo-skill").mkdir(parents=True)
        (base / "rules").mkdir(parents=True)
        (base / "hooks").mkdir(parents=True)

        valid_skill = (
            "---\n"
            "name: demo-skill\n"
            'description: "[run] Demo skill concise description. T: demo."\n'
            "---\n\n# Demo\n"
        )
        (base / "skills" / "demo-skill" / "SKILL.md").write_bytes(valid_skill.encode("utf-8"))
        (base / "skills" / "SKILL_INDEX.md").write_bytes(
            b"# SKILL_INDEX.md (1 Skills \xc2\xb7 1 Rules \xc2\xb7 1 Hooks)\n\n## TIER 1 (1)\n- `demo-skill` \xe2\x80\x94 demo\n"
        )
        (base / "rules" / "agents.md").write_bytes(b"# Agents\n")
        (base / "hooks" / "check.js").write_bytes(b"// ok\n")
        (base / "hooks.json").write_bytes(b'{"h": {}}\n')

        errs, warns, _ = lint_agents_dir(base)
        assert not errs and not warns, f"Valid fixture failed: {errs} {warns}"

        # Test 1: UTF-8 BOM detection
        (base / "rules" / "agents.md").write_bytes(UTF8_BOM + b"# Agents\n")
        errs, _, _ = lint_agents_dir(base)
        assert any("BOM:" in e for e in errs), f"Expected BOM error, got {errs}"
        (base / "rules" / "agents.md").write_bytes(b"# Agents\n")

        # Test 2: __pycache__ detection
        pc = base / "skills" / "demo-skill" / "__pycache__"
        pc.mkdir()
        errs, _, _ = lint_agents_dir(base)
        assert any("BYTECODE:" in e for e in errs), f"Expected BYTECODE error, got {errs}"
        pc.rmdir()

        # Test 3: Description > 125 chars
        long_desc = "x" * 130
        (base / "skills" / "demo-skill" / "SKILL.md").write_bytes(
            f"---\nname: demo-skill\ndescription: \"{long_desc}\"\n---\n".encode("utf-8")
        )
        errs, _, _ = lint_agents_dir(base)
        assert any("DESC_LEN:" in e for e in errs), f"Expected DESC_LEN error, got {errs}"

        # Test 4: SKILL.md > 200 lines
        (base / "skills" / "demo-skill" / "SKILL.md").write_bytes(
            (valid_skill + ("\nline" * 205)).encode("utf-8")
        )
        errs, _, _ = lint_agents_dir(base)
        assert any("BLOAT:" in e for e in errs), f"Expected BLOAT error, got {errs}"
        (base / "skills" / "demo-skill" / "SKILL.md").write_bytes(valid_skill.encode("utf-8"))

        # Test 5: Index drift
        (base / "skills" / "orphan-skill").mkdir()
        (base / "skills" / "orphan-skill" / "SKILL.md").write_bytes(
            b'---\nname: orphan-skill\ndescription: "Orphan."\n---\n'
        )
        errs, _, _ = lint_agents_dir(base)
        assert any("INDEX_DRIFT:" in e for e in errs), f"Expected INDEX_DRIFT error, got {errs}"

    print("selftest: all 6 skill_lint checks OK")
    return 0


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return run_selftest()

    target = Path(argv[1]) if len(argv) > 1 else Path(".agents")
    errors, warnings, stats = lint_agents_dir(target)

    print(
        f"skill_lint: {target} | skills={stats['skills']} rules={stats['rules']} "
        f"hooks={stats['hooks']} | errors={len(errors)} warnings={len(warnings)}"
    )
    for w in warnings:
        print(f"  WARN  {w}")
    for e in errors:
        print(f"  FAIL  {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
