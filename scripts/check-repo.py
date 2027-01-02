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
import re
forbidden = re.compile(r"(^|/)(\.env($|\.)|\.envrc$|id_rsa|id_ed25519|credentials[^/]*\.json$)|\.(pem|key|p12|pfx)$", re.I)
bad = []
for path in root.rglob("*"):
    if ".git" in path.parts or not path.is_file():
        continue
    rel = path.relative_to(root).as_posix()
    if forbidden.search(rel) and not rel.endswith(".env.example"):
        bad.append(rel)
if bad:
    print("Berkas terlarang:", ", ".join(sorted(bad))); sys.exit(1)
# Sintaks Python statis tanpa menjalankan aplikasi.
import py_compile
for src in ["run.py", "gui_klasifikasi.py", "upload_image.py",
            "klasifikasi.py", "tests/test_klasifikasi.py"]:
    py_compile.compile(str(root / src), doraise=True)
print("check-repo ok:", len(required), "berkas wajib ada, nama secret bersih, sintaks Python ok")
