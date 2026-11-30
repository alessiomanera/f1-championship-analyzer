"""Run the project CI checks locally before committing or opening a PR."""

import subprocess

CHECKS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Lint (ruff)", ("uv", "run", "ruff", "check", ".")),
    ("Formatting (ruff)", ("uv", "run", "ruff", "format", "--check", ".")),
    (
        "PEP 8 style (pycodestyle)",
        (
            "uv",
            "run",
            "python",
            "-m",
            "pycodestyle",
            "main.py",
            "src",
            "tests",
            "scripts/check.py",
        ),
    ),
    ("Tests (pytest)", ("uv", "run", "pytest")),
)


def main() -> int:
    """Run each check in order and stop on the first failure."""
    for label, command in CHECKS:
        print(f"==> {label}: {' '.join(command)}", flush=True)
        result = subprocess.run(command)
        if result.returncode != 0:
            return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
