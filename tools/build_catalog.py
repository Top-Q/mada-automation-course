"""Build the action catalog: what the automation can already do, read from the docstrings.

The catalog is for agents (and people) who write new tests. It lists every page object and
driver class with its public methods, so a test writer reuses an existing action instead of
inventing a new locator. It is generated from the code, never written by hand.

Docstring format, for classes and public methods:

    \"\"\"
    Description: Open the intake form and submit a new call.
    Aliases: new call, intake call, report emergency
    Prerequisite: the command center is open
    Observable: a new card in the incident queue, status REPORTED
    \"\"\"

The `Description:` label is optional: without it, the first paragraph is the description.
The other field lines are optional too, and the fields may come in any order. Aliases are
comma-separated. Long text may wrap onto the next lines; a blank line ends it.

Usage:
    uv run python tools/build_catalog.py           # writes catalog/
    uv run python tools/build_catalog.py --check   # also fails if a docstring is missing
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parent.parent
SOURCES: tuple[str, ...] = ("pages", "drivers")
OUTPUT: Path = ROOT / "catalog"
FIELDS: dict[str, str] = {
    "description": "description",
    "aliases": "aliases",
    "prerequisite": "prerequisite",
    "prerequisites": "prerequisite",
    "observable": "observable",
}


@dataclass
class Doc:
    description: str = ""
    aliases: list[str] = field(default_factory=list)
    prerequisite: str = ""
    observable: str = ""


@dataclass
class Method:
    name: str
    signature: str
    returns: str
    description: str
    aliases: list[str]
    prerequisite: str
    observable: str


@dataclass
class ClassEntry:
    className: str
    module: str
    file: str
    description: str
    aliases: list[str]
    methods: list[Method]


def parse_docstring(text: str | None) -> Doc:
    """Split a docstring into its description and its field lines."""
    if not text:
        return Doc()
    parts: dict[str, list[str]] = {"description": []}
    current: str | None = "description"
    for line in text.strip().splitlines():
        key, sep, value = line.strip().partition(":")
        name = FIELDS.get(key.strip().lower()) if sep else None
        if name is not None:
            # A labelled description wins over any free text before it.
            parts[name] = [value]
            current = name
        elif not line.strip():
            # A blank line ends the field; later free text is ignored.
            current = None
        elif current is not None:
            parts[current].append(line)
    joined = {name: " ".join(" ".join(lines).split()) for name, lines in parts.items()}
    return Doc(
        description=joined["description"],
        aliases=[a.strip() for a in joined.get("aliases", "").split(",") if a.strip()],
        prerequisite=joined.get("prerequisite", ""),
        observable=joined.get("observable", ""),
    )


def signature_of(fn: ast.FunctionDef) -> tuple[str, str]:
    """The method's parameters (without self) and its return annotation, as written."""
    args = fn.args
    params: list[str] = []
    positional = args.posonlyargs + args.args
    defaults = [None] * (len(positional) - len(args.defaults)) + list(args.defaults)
    for arg, default in zip(positional, defaults):
        if arg.arg in ("self", "cls"):
            continue
        text = arg.arg
        if arg.annotation is not None:
            text += f": {ast.unparse(arg.annotation)}"
        if default is not None:
            text += f" = {ast.unparse(default)}"
        params.append(text)
    for arg, kw_default in zip(args.kwonlyargs, args.kw_defaults):
        text = arg.arg + (f": {ast.unparse(arg.annotation)}" if arg.annotation else "")
        if kw_default is not None:
            text += f" = {ast.unparse(kw_default)}"
        params.append(text)
    returns = ast.unparse(fn.returns) if fn.returns is not None else ""
    return f"{fn.name}({', '.join(params)})", returns


def scan(path: Path) -> tuple[list[ClassEntry], list[str]]:
    """Read one module. Returns its public classes and the docstrings it is missing."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    rel = path.relative_to(ROOT).as_posix()
    module = rel.removesuffix(".py").replace("/", ".")
    entries: list[ClassEntry] = []
    missing: list[str] = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or node.name.startswith("_"):
            continue
        class_doc = parse_docstring(ast.get_docstring(node))
        if not class_doc.description:
            missing.append(f"{rel}: class {node.name}")
        methods: list[Method] = []
        for item in node.body:
            if not isinstance(item, ast.FunctionDef) or item.name.startswith("_"):
                continue
            doc = parse_docstring(ast.get_docstring(item))
            if not doc.description:
                missing.append(f"{rel}: {node.name}.{item.name}()")
            sig, returns = signature_of(item)
            methods.append(Method(item.name, sig, returns, doc.description, doc.aliases,
                                  doc.prerequisite, doc.observable))
        entries.append(ClassEntry(node.name, module, rel, class_doc.description,
                                  class_doc.aliases, methods))
    return entries, missing


def build() -> tuple[list[ClassEntry], list[str]]:
    """Scan every source folder. Returns all classes and every missing docstring."""
    classes: list[ClassEntry] = []
    missing: list[str] = []
    for folder in SOURCES:
        for path in sorted((ROOT / folder).rglob("*.py")):
            if path.name == "__init__.py" or "__pycache__" in path.parts:
                continue
            found, gaps = scan(path)
            classes += found
            missing += gaps
    return classes, missing


def write(classes: list[ClassEntry]) -> None:
    """Write catalog/catalog-index.json and one file per class."""
    OUTPUT.mkdir(exist_ok=True)
    for old in OUTPUT.glob("*.json"):
        old.unlink()
    index = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "howToUse": "Pick a class by its description or aliases, then open its file.",
        "classes": [
            {"className": c.className, "module": c.module, "description": c.description,
             "aliases": c.aliases, "file": f"{c.className}.json"}
            for c in classes
        ],
    }
    (OUTPUT / "catalog-index.json").write_text(json.dumps(index, indent=2) + "\n",
                                               encoding="utf-8")
    for c in classes:
        (OUTPUT / f"{c.className}.json").write_text(json.dumps(asdict(c), indent=2) + "\n",
                                                    encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the action catalog from docstrings.")
    parser.add_argument("--check", action="store_true",
                        help="exit with 1 if a public class or method has no docstring")
    args = parser.parse_args()
    classes, missing = build()
    write(classes)
    methods = sum(len(c.methods) for c in classes)
    print(f"catalog/: {len(classes)} classes, {methods} methods")
    for gap in missing:
        print(f"  missing docstring: {gap}")
    return 1 if args.check and missing else 0


if __name__ == "__main__":
    sys.exit(main())
