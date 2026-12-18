"""Repository hygiene regression tests: prevent personal PII or local paths in repo."""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Build patterns dynamically so this test file contains zero literal PII tokens.
_DISALLOWED_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("personal_first_name", re.compile(r"\b" + "ya" + "sh" + r"\b", re.IGNORECASE)),
    ("personal_last_name", re.compile(r"\b" + "sha" + "rma" + r"\b", re.IGNORECASE)),
    ("personal_handle", re.compile(r"(?<!github\.com/)" + "yash" + "h-stack", re.IGNORECASE)),
    ("personal_email_domain", re.compile(r"[a-zA-Z0-9._%+-]+@" + "gmail" + r"\.com", re.IGNORECASE)),
    ("local_win_path", re.compile(r"C:[\\/]Users[\\/]" + "yashs", re.IGNORECASE)),
    ("local_shell_prompt", re.compile("yashs" + "@traceops", re.IGNORECASE)),
    ("personal_city", re.compile(r"\b" + "Alw" + "ar\b", re.IGNORECASE)),
    ("personal_state", re.compile(r"\b" + "Rajas" + "than\b", re.IGNORECASE)),
    ("personal_fellowship", re.compile("Hand" + "shake AI", re.IGNORECASE)),
    ("personal_degree", re.compile("MCA AI/ML", re.IGNORECASE)),
    ("phone_number", re.compile(r"\+91[\s-]?\d{10}")),
]

_SCAN_EXTENSIONS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".md", ".toml", ".yml", ".yaml",
    ".sh", ".ps1", ".json", ".css", ".html",
}

_SKIP_DIRS = {"node_modules", ".next", "out", ".git", "__pycache__", ".tmp_agentest"}


def _iter_repo_files() -> list[Path]:
    """Enumerate tracked files plus docs/ and web/src/ files."""
    candidates: set[Path] = set()
    git_bin = shutil.which("git")
    if git_bin:
        try:
            res = subprocess.run(  # noqa: S603
                [git_bin, "ls-files"],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=True,
            )
            for line in res.stdout.splitlines():
                p = REPO_ROOT / line.strip()
                if p.is_file():
                    candidates.add(p)
        except (subprocess.SubprocessError, OSError):
            pass

    for extra_dir in ("docs", "web/src", "tests", "traceops", "dashboard"):
        base = REPO_ROOT / extra_dir
        if base.exists():
            for p in base.rglob("*"):
                if p.is_file() and not any(part in _SKIP_DIRS for part in p.parts):
                    candidates.add(p)

    return sorted(
        p for p in candidates
        if p.suffix.lower() in _SCAN_EXTENSIONS
        and p.name != "package-lock.json"
        and p.resolve() != Path(__file__).resolve()
    )


def test_no_personal_pii_or_local_paths_in_repo() -> None:
    """Fail CI if personal names, emails, handles, phone numbers, or local paths appear."""
    violations: list[str] = []
    for file_path in _iter_repo_files():
        rel = file_path.relative_to(REPO_ROOT).as_posix()
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, pattern in _DISALLOWED_PATTERNS:
            for match in pattern.finditer(content):
                line_no = content.count("\n", 0, match.start()) + 1
                violations.append(f"{rel}:{line_no} [{label}] -> {match.group(0)!r}")

    assert not violations, "Personal PII or local paths detected:\n" + "\n".join(violations)
