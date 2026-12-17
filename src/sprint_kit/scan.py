"""Refuse to publish text that holds keys, emails, IDs or workspace addresses."""
from __future__ import annotations

import re
from pathlib import Path

PATTERNS = [
    ("API key (sk-)", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Databricks token", re.compile(r"\bdapi[0-9a-f]{32}\b")),
    ("32-character hex key", re.compile(r"\b[0-9a-fA-F]{32}\b")),
    ("email address", re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)*\.[A-Za-z]{2,}\b")),
    ("GUID (account or subscription ID)", re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")),
    ("Azure Databricks workspace URL", re.compile(r"adb-\d+\.\d+\.azuredatabricks\.net")),
    ("Databricks workspace URL", re.compile(r"[\w-]+\.cloud\.databricks\.com")),
    ("Azure resource endpoint", re.compile(r"[\w-]+\.(openai\.azure\.com|search\.windows\.net|cognitiveservices\.azure\.com|vault\.azure\.net|(blob|dfs)\.core\.windows\.net)")),
    ("SAS token signature", re.compile(r"[?&]sig=")),
    ("long base64 key", re.compile(r"[A-Za-z0-9+/]{40,}={0,2}")),
]


class UnsafeContent(Exception):
    def __init__(self, path, findings):
        self.path, self.findings = path, findings
        detail = "; ".join(f"line {n}: {why}" for n, why in findings)
        super().__init__(f"{path} is not safe to publish: {detail}")


def find_secrets(text: str) -> list[tuple[int, str]]:
    found = []
    for n, line in enumerate(text.splitlines(), start=1):
        for why, rx in PATTERNS:
            if rx.search(line):
                found.append((n, why))
                break
    return found


def assert_clean(path) -> None:
    findings = find_secrets(Path(path).read_text())
    if findings:
        raise UnsafeContent(path, findings)
