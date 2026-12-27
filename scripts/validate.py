#!/usr/bin/env python3
"""
Validate Mihomo classical rule-provider YAML files under rules/:
- Ensures `payload:` header is present
- Ensures every rule uses a valid Mihomo classical rule type
- Ensures no accidental target (,DIRECT / ,PROXY / ,REJECT) is appended inside classical rule-sets
- Ensures no duplicate rules within the same file
- Ensures no personal IPs, proxy URIs, or credential fields leak into the public repository
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_DIR = os.path.join(ROOT, "rules")
EXPECTED_FILES = [
    "direct_override.yaml",
    "proxy_override.yaml",
    "direct.yaml",
    "proxy.yaml",
]

VALID_TYPES = {
    "DOMAIN",
    "DOMAIN-SUFFIX",
    "DOMAIN-KEYWORD",
    "DOMAIN-REGEX",
    "DOMAIN-WILDCARD",
    "GEOSITE",
    "GEOIP",
    "SRC-GEOIP",
    "IP-ASN",
    "SRC-IP-ASN",
    "IP-CIDR",
    "IP-CIDR6",
    "SRC-IP-CIDR",
    "IP-SUFFIX",
    "SRC-IP-SUFFIX",
    "SRC-PORT",
    "DST-PORT",
    "IN-PORT",
    "DSCP",
    "PROCESS-NAME",
    "PROCESS-PATH",
    "PROCESS-NAME-REGEX",
    "PROCESS-PATH-REGEX",
    "PROCESS-NAME-WILDCARD",
    "PROCESS-PATH-WILDCARD",
    "NETWORK",
    "UID",
    "IN-TYPE",
    "IN-USER",
    "IN-NAME",
    "AND",
    "OR",
    "NOT",
}

FORBIDDEN_TARGETS = {"DIRECT", "PROXY", "REJECT", "REJECT-DROP", "PASS", "COMPATIBLE"}
FORBIDDEN_PATTERNS = [
    re.compile(r"\b192\.168\.\d+\.\d+\b"),
    re.compile(r"\b10\.\d+\.\d+\.\d+\b"),
    re.compile(r"\b(vless|vmess|trojan|ss|ssr|hysteria2|tuic)://", re.IGNORECASE),
    re.compile(r"^\s*(password|uuid|secret|server|private-key)\s*:", re.IGNORECASE),
]


def validate_file(path: str) -> tuple[int, list[str]]:
    errors: list[str] = []
    seen: set[str] = set()
    has_payload = False
    count = 0

    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, start=1):
            line = raw.strip()
            for pat in FORBIDDEN_PATTERNS:
                if pat.search(line):
                    errors.append(f"{os.path.basename(path)}:{lineno}: forbidden sensitive pattern matched")

            if not line or line.startswith("#"):
                continue
            if line == "payload:":
                has_payload = True
                continue
            if not has_payload:
                errors.append(f"{os.path.basename(path)}:{lineno}: unexpected content before 'payload:': {line}")
                continue
            if not line.startswith("- "):
                errors.append(f"{os.path.basename(path)}:{lineno}: expected '- <RULE>', got: {line}")
                continue

            entry = line[2:].strip()
            if (entry.startswith('"') and entry.endswith('"')) or (entry.startswith("'") and entry.endswith("'")):
                entry = entry[1:-1].strip()

            parts = [p.strip() for p in entry.split(",")]
            if len(parts) < 2:
                errors.append(f"{os.path.basename(path)}:{lineno}: malformed rule (missing payload): {entry}")
                continue

            tp = parts[0].upper()
            if tp not in VALID_TYPES:
                errors.append(f"{os.path.basename(path)}:{lineno}: unsupported classical rule type {tp!r}")
                continue

            if tp not in ("AND", "OR", "NOT"):
                for extra in parts[2:]:
                    if extra.upper() in FORBIDDEN_TARGETS:
                        errors.append(
                            f"{os.path.basename(path)}:{lineno}: classical rule-set must NOT include target {extra!r}: {entry}"
                        )
                    elif extra != "no-resolve" and extra != "src":
                        errors.append(
                            f"{os.path.basename(path)}:{lineno}: unexpected rule parameter {extra!r}: {entry}"
                        )

            key = entry.lower()
            if key in seen:
                errors.append(f"{os.path.basename(path)}:{lineno}: duplicate rule: {entry}")
            seen.add(key)
            count += 1

    if not has_payload:
        errors.append(f"{os.path.basename(path)}: missing 'payload:' header")
    if count == 0:
        errors.append(f"{os.path.basename(path)}: contains 0 rules")
    return count, errors


def main() -> int:
    total = 0
    all_errors: list[str] = []

    for fname in EXPECTED_FILES:
        fpath = os.path.join(RULES_DIR, fname)
        if not os.path.isfile(fpath):
            all_errors.append(f"Missing required rule file: rules/{fname}")
            continue
        count, errs = validate_file(fpath)
        total += count
        all_errors.extend(errs)
        print(f"  rules/{fname}: {count} rules" + (" [OK]" if not errs else f" [{len(errs)} errors]"))

    if all_errors:
        print("\nValidation FAILED:", file=sys.stderr)
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"\nValidation PASSED: {len(EXPECTED_FILES)} files, {total} total rules.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
