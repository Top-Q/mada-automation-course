"""Check the knowledge vault: every link leads somewhere, and only people approve test cases.

It checks every note in vault/notes/ and every test case in vault/test-cases/:

- vault/notes/ has notes, so a renamed or moved folder is reported
- the file name is the ID, and the ID fits the type of the note
- a note names its source, and that heading exists in the PRD
- every [[link]] leads to a note that exists, and every note is linked to another one
- a test case has preconditions, steps, an expected result and links to its requirements
- an approved test case says who approved it, and a draft doesn't

Drafts are listed, but they are not an error.

Usage:
    uv run python tools/check_vault.py    # exits with 1 if something is wrong
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parent.parent
VAULT: Path = ROOT / "vault"
PREFIXES: dict[str, str] = {
    "requirement": "REQ-",
    "rule": "BR-",
    "screen": "SCR-",
    "api": "API-",
    "record": "ENT-",
    "user": "USR-",
    "term": "TERM-",
    "channel": "CH-",
    "quality": "NFR-",
    "test-case": "TC-",
}
STATUSES: tuple[str, ...] = ("draft", "approved")
SECTIONS: tuple[str, ...] = ("Preconditions", "Steps", "Expected result")
LINK: re.Pattern[str] = re.compile(r"\[\[([^\]|#]+)(?:#([^\]|]+))?(?:\|[^\]]*)?\]\]")


@dataclass
class Note:
    """One Markdown file: its properties, its text and the notes it links to."""

    path: Path
    properties: dict[str, str]
    body: str
    links: list[tuple[str, str]] = field(default_factory=list)

    @property
    def name(self) -> str:
        return self.path.stem

    @property
    def type(self) -> str:
        return self.properties.get("type", "")


def read_note(path: Path) -> Note:
    """Read a note. A property is one `key: value` line, or a key with `- value` lines below it."""
    text: str = path.read_text(encoding="utf-8-sig")
    properties: dict[str, str] = {}
    body: str = text
    match = re.match(r"---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    if match:
        body = text[match.end():]
        key: str = ""
        for line in match.group(1).splitlines():
            pair = re.match(r"([A-Za-z_]+):(.*)", line)
            if pair:
                key = pair.group(1)
                properties[key] = clean(pair.group(2))
            elif key and line.strip():
                properties[key] = f"{properties[key]} {line.strip()}".strip()
    return Note(path, properties, body, LINK.findall(text))


def clean(value: str) -> str:
    """Drop the quotes around a property, and treat an empty value as missing."""
    value = value.strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1].strip()
    return "" if value in ("", "null", "~", "[]") else value


def section(body: str, title: str) -> str:
    """The text under a `## title` heading, or an empty string."""
    match = re.search(rf"^## {re.escape(title)}[ \t]*\n(.*?)(?=^## |\Z)", body,
                      re.DOTALL | re.MULTILINE)
    return match.group(1).strip() if match else ""


def check_note(note: Note) -> list[str]:
    """What is wrong in the properties of one note or test case."""
    problems: list[str] = []
    if note.properties.get("id", "") != note.name:
        problems.append(f"{note.name}: the file name and the id must be the same")
    if note.type not in PREFIXES:
        problems.append(f"{note.name}: unknown type '{note.type}'")
    elif not note.name.startswith(PREFIXES[note.type]):
        problems.append(f"{note.name}: a {note.type} ID starts with {PREFIXES[note.type]}")
    if note.type == "test-case":
        problems += check_test_case(note)
    elif not LINK.search(note.properties.get("source", "")):
        problems.append(f"{note.name}: 'source' must link to a heading in the PRD")
    return problems


def check_test_case(note: Note) -> list[str]:
    """What is wrong in the sections and the approval of one test case."""
    problems: list[str] = [f"{note.name}: '## {title}' is missing or empty"
                           for title in SECTIONS if not section(note.body, title)]
    requirements: list[str] = [name for name, _ in
                               LINK.findall(note.properties.get("requirements", ""))]
    if not requirements:
        problems.append(f"{note.name}: 'requirements' must link to at least one requirement")
    problems += [f"{note.name}: {name} in 'requirements' is not a requirement"
                 for name in requirements if not name.startswith(PREFIXES["requirement"])]
    status: str = note.properties.get("status", "")
    approved_by: str = note.properties.get("approved_by", "")
    if status not in STATUSES:
        problems.append(f"{note.name}: status must be draft or approved, not '{status}'")
    if status == "approved" and not approved_by:
        problems.append(f"{note.name}: it is approved, but 'approved_by' is empty")
    if status == "draft" and approved_by:
        problems.append(f"{note.name}: it is a draft, but 'approved_by' has a name")
    return problems


def check_links(notes: dict[str, Note], headings: dict[str, set[str]]) -> list[str]:
    """Links that lead nowhere, grouped by target, and notes without any link to another note."""
    problems: list[str] = []
    missing: defaultdict[str, set[str]] = defaultdict(set)
    connected: set[str] = set()
    for note in notes.values():
        for target, heading in note.links:
            if target in headings:
                if heading and heading not in headings[target]:
                    problems.append(f"{note.name}: {target} has no heading '{heading}'")
            elif target not in notes:
                missing[target].add(note.name)
            elif target != note.name:
                connected.update((target, note.name))
    problems += [f"{target} doesn't exist, but these notes link to it: {', '.join(sorted(names))}"
                 for target, names in sorted(missing.items())]
    problems += [f"{name}: no other note is linked to it" for name in sorted(notes)
                 if name not in connected]
    return problems


def main() -> int:
    paths: list[Path] = [path for folder in ("notes", "test-cases")
                         for path in sorted((VAULT / folder).rglob("*.md"))]
    problems: list[str] = []
    notes: dict[str, Note] = {}
    for path in paths:
        note: Note = read_note(path)
        if note.name in notes:
            problems.append(f"{note.name}: there are two files with this ID")
        notes[note.name] = note
        problems += check_note(note)
    headings: dict[str, set[str]] = {
        path.stem: set(re.findall(r"^#+ (.+?)[ \t]*$", path.read_text(encoding="utf-8-sig"),
                                  re.MULTILINE))
        for path in (VAULT / "sources").glob("*.md")
    }
    problems += check_links(notes, headings)
    if all(note.type == "test-case" for note in notes.values()):
        problems.append("vault/notes/ has no notes. Was the folder renamed or moved?")

    cases: list[Note] = [note for note in notes.values() if note.type == "test-case"]
    drafts: list[str] = [note.name for note in cases
                         if note.properties.get("status") != "approved"]
    links: set[tuple[str, str]] = {(note.name, target) for note in notes.values()
                                   for target, _ in note.links if target in notes}
    print(f"vault/: {len(notes) - len(cases)} notes, {len(cases)} test cases, {len(links)} links")
    if cases:
        print(f"  approved: {len(cases) - len(drafts)} of {len(cases)}")
    if drafts:
        print(f"  waiting for a person: {', '.join(drafts)}")
    for problem in problems:
        print(f"  problem: {problem}")
    print(f"Problems: {len(problems)}" if problems else "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
