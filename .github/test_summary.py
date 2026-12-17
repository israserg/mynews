"""Turn pytest's JUnit XML into markdown for the GitHub job summary. Usage: test_summary.py report.xml"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ICONS = {"passed": "✅", "failed": "❌", "error": "💥", "skipped": "⏭️"}


def cell(text: str) -> str:
    """Keep outside text (test names, messages) from breaking out of a table cell."""
    text = " ".join(text.split())[:200]
    return text.replace("&", "&amp;").replace("<", "&lt;").replace("|", "\\|").replace("`", "'")


def outcome(case: ET.Element) -> tuple[str, str]:
    for tag, name in (("failure", "failed"), ("error", "error"), ("skipped", "skipped")):
        found = case.find(tag)
        if found is not None:
            return name, found.get("message", "")
    return "passed", ""


def summary(path: Path) -> str:
    if not path.is_file():
        return "## Test results\n\n❌ No report: the tests did not run. See the job log.\n"
    cases = []
    for case in ET.parse(path).getroot().iter("testcase"):
        result, message = outcome(case)
        file = case.get("classname", "").split(".")[-1]
        cases.append((file, case.get("name", ""), result, message, float(case.get("time", 0))))
    count = {name: sum(c[2] == name for c in cases) for name in ICONS}
    lines = ["## Test results", "",
             " · ".join(f"{ICONS[n]} {count[n]} {n}" for n in ICONS if count[n] or n in ("passed", "failed")),
             f"· ⏱️ {sum(c[4] for c in cases):.1f} s", ""]
    bad = [c for c in cases if c[2] in ("failed", "error")]
    if bad:
        lines += ["### Failures", "", "| Test | Message |", "|---|---|"]
        lines += [f"| {cell(c[0])}::{cell(c[1])} | {cell(c[3])} |" for c in bad]
        lines.append("")
    lines += ["<details><summary>All tests</summary>", "", "| | File | Test | Time |", "|---|---|---|---|"]
    lines += [f"| {ICONS[c[2]]} | {cell(c[0])} | {cell(c[1])} | {c[4]:.2f} s |" for c in sorted(cases)]
    lines += ["", "</details>"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(summary(Path(sys.argv[1])))
