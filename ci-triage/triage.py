"""Summarize common CI failures from local text logs."""
import argparse
import json
from pathlib import Path
import re
import sys

ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
SECRETS = (
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+|sk-(?:ant-)?[A-Za-z0-9_-]{12,}|AKIA[A-Z0-9]{16})\b"),
    re.compile(r"(?i)\b(?:password|token|api[_-]?key|secret|authorization)\s*[:=]\s*(?:bearer\s+)?(?:\"[^\"]*\"|'[^']*'|[^\s,;]+)"),
    re.compile(r"(?i)(https?://)[^\s/@]+:[^\s/@]+@"),
)
RULES = (
    ("tests", r"\b(?:AssertionError|tests? failed|FAILED [^\s]+::|[1-9]\d* failed)\b", "Run the failing test locally and compare the expected and actual values."),
    ("dependencies", r"No matching distribution found|ModuleNotFoundError|ERESOLVE|Cannot find module|Could not find a version", "Check the dependency manifest, lockfile and runtime version used in CI."),
    ("permissions", r"Permission denied|Resource not accessible by integration|403 Forbidden|401 Unauthorized", "Check the failing command, its identity and the minimum permissions it needs."),
    ("capacity", r"No space left on device|out of memory|OOMKilled|exit code 137\b", "Check runner memory and storage, and inspect which step exhausted them."),
    ("configuration", r"Invalid workflow file|yaml\.scanner\.ScannerError|Unexpected value|YAML syntax error", "Check the workflow or configuration file near the reported location."),
    ("network", r"Could not resolve host|Connection timed out|ECONNRESET|ETIMEDOUT", "Check DNS, service availability and runner connectivity."),
    ("process", r"Process completed with exit code [1-9]\d*|^##\[error\]", "Inspect the preceding log lines to identify the command that failed."),
)
RULES = tuple((kind, re.compile(pattern, re.I), hint) for kind, pattern, hint in RULES)


def analyze(lines, limit):
    findings = []
    seen = set()
    for number, raw in enumerate(lines, start=1):
        line = ANSI.sub("", raw).strip()
        for secret in SECRETS:
            line = secret.sub("[REDACTED]", line)
        # Escape control characters in report excerpts and cap their length.
        excerpt = "".join(char if char.isprintable() else " " for char in line)[:350]
        for kind, pattern, hint in RULES:
            if pattern.search(line):
                key = (kind, excerpt)
                if key not in seen:
                    seen.add(key)
                    findings.append(dict(line=number, category=kind, evidence=excerpt, next_check=hint))
                break
        if len(findings) >= limit:
            break
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", help="Path to a UTF-8 CI log, or - for stdin.")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--limit", type=int, default=20, help="Maximum unique findings.")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    try:
        if args.log == "-":
            findings = analyze(sys.stdin, args.limit)
        else:
            with Path(args.log).open(encoding="utf-8", errors="replace") as stream:
                findings = analyze(stream, args.limit)
    except OSError as error:
        parser.exit(2, f"Cannot read log: {error}\n")
    if args.format == "json":
        print(json.dumps({"findings": findings}, indent=2, ensure_ascii=True))
    elif findings:
        for item in findings:
            print(f"{item['line']} [{item['category']}] {item['evidence']}")
            print(f"    Check: {item['next_check']}")
    else:
        print("No known failure signatures found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
