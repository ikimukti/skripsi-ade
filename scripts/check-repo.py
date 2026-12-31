#!/usr/bin/env python3
"""Pemeriksa tata kelola repo: hanya keberadaan berkas, tidak menjalankan aplikasi."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
required = ["README.md", "LICENSE", "AGENTS.md", "CONTRIBUTING.md", "SECURITY.md",
            ".gitignore", "requirements.txt",
            ".github/ISSUE_TEMPLATE/bug.md",
            ".github/ISSUE_TEMPLATE/fitur.md",
            ".github/ISSUE_TEMPLATE/audit.md",
            ".github/CODEOWNERS", ".github/ISSUE_TEMPLATE/config.yml",
            ".github/dependabot.yml", ".github/pull_request_template.md"]
missing = [p for p in required if not (root / p).is_file()]
if missing:
    print("Berkas wajib hilang:", ", ".join(missing)); sys.exit(1)
print("check-repo ok:", len(required), "berkas wajib ada")
