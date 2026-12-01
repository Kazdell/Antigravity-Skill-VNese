#!/usr/bin/env python3
"""
PR Analyzer - Analyze git diff size, complexity, and risk factors before line-by-line review.

Usage:
    git diff main...HEAD | python pr_analyzer.py [--stats]
    python pr_analyzer.py --diff-file diff.patch [--stats]
"""

import argparse
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, List

RISK_NO_TESTS = "NO_TEST_CHANGES"


@dataclass
class FileStats:
    """Statistics for a single file in a diff."""

    filename: str
    additions: int = 0
    deletions: int = 0
    is_test: bool = False
    is_config: bool = False
    language: str = "unknown"


@dataclass
class PRAnalysis:
    """Aggregated PR triage metrics."""

    total_files: int
    total_additions: int
    total_deletions: int
    files: List[FileStats]
    complexity_score: float
    size_category: str
    estimated_review_time: int
    risk_factors: List[str]
    suggestions: List[str]


def detect_language(filename: str) -> str:
    """Detect programming language from file extension."""
    _, ext = os.path.splitext(filename)
    extensions = {
        ".py": "Python",
        ".js": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript/React",
        ".jsx": "JavaScript/React",
        ".rs": "Rust",
        ".go": "Go",
        ".c": "C",
        ".h": "C/C++",
        ".cpp": "C++",
        ".hpp": "C++",
        ".java": "Java",
        ".kt": "Kotlin",
        ".swift": "Swift",
        ".rb": "Ruby",
        ".php": "PHP",
        ".cs": "C#",
        ".vue": "Vue",
        ".svelte": "Svelte",
        ".sql": "SQL",
        ".md": "Markdown",
        ".json": "JSON",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".toml": "TOML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".html": "HTML",
        ".xml": "XML",
    }
    return extensions.get(ext.lower(), "unknown")


def is_test_file(filename: str) -> bool:
    """Check whether a path corresponds to a test file."""
    test_patterns = [
        r"(?:^|/)test_[^/]+\.py$",
        r"[^/]+_test\.",
        r"[^/]+Test\.java$",
        r"[^/]+Tests\.cs$",
        r"[^/]+\.(test|spec)\.(js|ts|tsx|jsx)$",
        r"(?:^|/)tests?/",
        r"(?:^|/)__tests__/",
        r"(?:^|/)spec/",
    ]
    return any(re.search(pattern, filename) for pattern in test_patterns)


def is_config_file(filename: str) -> bool:
    """Check whether a file is configuration, build manifest, or CI workflow."""
    basename = os.path.basename(filename)
    if basename.startswith(".env"):
        return True

    known_config_names = {
        "package.json",
        "package-lock.json",
        "pnpm-lock.yaml",
        "tsconfig.json",
        "biome.json",
        "pom.xml",
        "build.gradle",
        "build.gradle.kts",
        "Cargo.toml",
        "Cargo.lock",
        "go.mod",
        "go.sum",
        "pyproject.toml",
        "Dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
        ".gitignore",
    }
    if basename in known_config_names:
        return True

    config_path_patterns = [
        r"\.github/workflows/[^/]+\.ya?ml$",
        r"(?:^|/)config/",
        r"config\.",
    ]
    return any(re.search(pattern, filename) for pattern in config_path_patterns)


def parse_diff(diff_content: str) -> List[FileStats]:
    """Parse unified git diff output into per-file line counts."""
    files: List[FileStats] = []
    current_file = None

    for line in diff_content.splitlines():
        if line.startswith("diff --git"):
            if current_file:
                files.append(current_file)
            match = re.match(r"diff --git a/(.+?) b/\1$", line)
            if not match:
                match = re.search(r" b/(.+)$", line)
            if match:
                filename = match.group(1)
                current_file = FileStats(
                    filename=filename,
                    language=detect_language(filename),
                    is_test=is_test_file(filename),
                    is_config=is_config_file(filename),
                )
            else:
                current_file = None
        elif current_file:
            if line.startswith("+") and not line.startswith("+++"):
                current_file.additions += 1
            elif line.startswith("-") and not line.startswith("---"):
                current_file.deletions += 1

    if current_file:
        files.append(current_file)
    return files


def calculate_complexity(files: List[FileStats]) -> float:
    """Compute a normalized complexity score between 0.0 and 1.0."""
    if not files:
        return 0.0

    total_changes = sum(f.additions + f.deletions for f in files)
    size_factor = min(total_changes / 1000, 1.0)
    file_factor = min(len(files) / 20, 1.0)

    test_lines = sum(f.additions + f.deletions for f in files if f.is_test)
    non_test_ratio = 1.0 - (test_lines / max(total_changes, 1))

    languages = {f.language for f in files if f.language != "unknown"}
    lang_factor = min(len(languages) / 5, 1.0)

    complexity = (
        size_factor * 0.4
        + file_factor * 0.2
        + non_test_ratio * 0.2
        + lang_factor * 0.2
    )
    return round(complexity, 2)


def categorize_size(total_changes: int) -> str:
    """Bucket PR size from XS to XL."""
    if total_changes < 50:
        return "XS (Extra Small)"
    if total_changes < 200:
        return "S (Small)"
    if total_changes < 400:
        return "M (Medium)"
    if total_changes < 800:
        return "L (Large)"
    return "XL (Extra Large) - Consider splitting"


def estimate_review_time(files: List[FileStats], complexity: float) -> int:
    """Estimate review time in minutes (clamped to 5..120)."""
    total_changes = sum(f.additions + f.deletions for f in files)
    adjusted_time = (total_changes / 20.0) * (1.0 + complexity)
    return max(5, min(120, int(adjusted_time)))


def identify_risk_factors(files: List[FileStats]) -> List[str]:
    """Flag common review risks from file paths and diff composition."""
    risks: List[str] = []
    total_changes = sum(f.additions + f.deletions for f in files)
    test_changes = sum(f.additions + f.deletions for f in files if f.is_test)

    if total_changes > 400:
        risks.append("Large PR (>400 lines) - review in focused passes")
    if test_changes == 0 and total_changes > 50:
        risks.append(f"{RISK_NO_TESTS}: No test changes - verify test coverage")
    elif total_changes > 100 and test_changes / max(total_changes, 1) < 0.2:
        risks.append("Low test ratio (<20%) - verify edge-case coverage")

    security_patterns = (".env", "auth", "security", "password", "token", "secret", "permission")
    for f in files:
        lower = f.filename.lower()
        if any(p in lower for p in security_patterns):
            risks.append(f"Security-sensitive file touched: {f.filename}")
            break

    for f in files:
        lower = f.filename.lower()
        if "migration" in lower or "changelog" in lower or f.language == "SQL":
            risks.append("Database migration/SQL changes detected - verify immutability & rollback")
            break

    config_files = [f for f in files if f.is_config]
    if config_files:
        risks.append(f"Configuration/CI changes in {len(config_files)} file(s)")

    return risks


def generate_suggestions(files: List[FileStats], complexity: float, risks: List[str]) -> List[str]:
    """Produce actionable triage recommendations."""
    suggestions: List[str] = []
    total_changes = sum(f.additions + f.deletions for f in files)

    if total_changes > 800:
        suggestions.append("Consider splitting this MR into smaller, atomic changes")
    if complexity > 0.7:
        suggestions.append("High complexity - run `/audit mr deep` (24-rule checklist)")
    if any(RISK_NO_TESTS in r for r in risks):
        suggestions.append("Verify whether unit/integration tests should accompany this change")

    languages = {f.language for f in files}
    if "TypeScript" in languages or "TypeScript/React" in languages:
        suggestions.append("TypeScript: check strict typing (no `any`) and subscription cleanup")
    if "Java" in languages:
        suggestions.append("Java: check module boundaries, BigDecimal for money, and N+1 queries")
    if "Rust" in languages:
        suggestions.append("Rust: check unwrap()/expect() usage and unsafe SAFETY invariants")
    if "SQL" in languages:
        suggestions.append("SQL: verify parameterized queries, indexes, and soft-delete filters")

    if not suggestions:
        suggestions.append("Standard `/audit mr lite` pass should suffice")
    return suggestions


def analyze_pr(diff_content: str) -> PRAnalysis:
    """Run full diff triage analysis."""
    files = parse_diff(diff_content)
    total_additions = sum(f.additions for f in files)
    total_deletions = sum(f.deletions for f in files)
    total_changes = total_additions + total_deletions
    complexity = calculate_complexity(files)
    risks = identify_risk_factors(files)
    suggestions = generate_suggestions(files, complexity, risks)

    return PRAnalysis(
        total_files=len(files),
        total_additions=total_additions,
        total_deletions=total_deletions,
        files=files,
        complexity_score=complexity,
        size_category=categorize_size(total_changes),
        estimated_review_time=estimate_review_time(files, complexity),
        risk_factors=risks,
        suggestions=suggestions,
    )


def print_analysis(analysis: PRAnalysis, show_files: bool = False) -> None:
    """Render an ASCII-safe triage summary."""
    print("=" * 60)
    print("PR TRIAGE ANALYSIS")
    print("=" * 60)
    print(f"Files changed : {analysis.total_files}")
    print(f"Line changes  : +{analysis.total_additions} / -{analysis.total_deletions} (total {analysis.total_additions + analysis.total_deletions})")
    print(f"Size category : {analysis.size_category}")
    print(f"Complexity    : {analysis.complexity_score}/1.0")
    print(f"Est. review   : ~{analysis.estimated_review_time} min")

    if analysis.risk_factors:
        print("\nRISK FACTORS:")
        for risk in analysis.risk_factors:
            print(f"  - {risk}")

    print("\nSUGGESTIONS:")
    for suggestion in analysis.suggestions:
        print(f"  - {suggestion}")

    if show_files:
        print("\nFILES BY LANGUAGE:")
        by_lang: Dict[str, List[FileStats]] = defaultdict(list)
        for f in analysis.files:
            by_lang[f.language].append(f)
        for lang, lang_files in sorted(by_lang.items()):
            print(f"  [{lang}]")
            for f in lang_files:
                tag = "[TEST]" if f.is_test else "[CFG]" if f.is_config else "[SRC]"
                print(f"    {tag} {f.filename} (+{f.additions}/-{f.deletions})")

    print("=" * 60)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze git diff complexity for MR triage")
    parser.add_argument("--diff-file", "-f", help="Path to unified diff file")
    parser.add_argument("--stats", "-s", action="store_true", help="Show per-file breakdown")
    args = parser.parse_args()

    try:
        if args.diff_file:
            with open(args.diff_file, "r", encoding="utf-8", errors="replace") as handle:
                diff_content = handle.read()
        elif not sys.stdin.isatty():
            diff_content = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        else:
            print("Usage: git diff main...HEAD | python pr_analyzer.py [--stats]")
            print("       python pr_analyzer.py --diff-file diff.patch [--stats]")
            sys.exit(1)
    except OSError as exc:
        print(f"Error reading diff input: {exc}", file=sys.stderr)
        sys.exit(1)

    if not diff_content.strip():
        print("No diff content provided")
        sys.exit(1)

    analysis = analyze_pr(diff_content)
    print_analysis(analysis, show_files=args.stats)


if __name__ == "__main__":
    main()
