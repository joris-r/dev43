#!/usr/bin/env python3
"""Brings docs/ from the form of Dev43 5.0.0-beta.90 or earlier to that of
beta.91. Temporary: deleted at 5.0.0.

  migrate_beta.py <root>      rewrites <root>/docs, then the paths cited by
                              the other files of <root>

It prints what is left to do by hand."""

import re
import subprocess
import sys
from pathlib import Path

DEFAULTS = {
    "ui": {"Inputs:": "Default inputs:", "Outcomes:": "Default outcomes:",
           "No answer:": "Default no answer:"},
    "api": {"Inputs:": "Default inputs:", "Failure:": "Default failure:",
            "Answers:": "Default answers:"},
    "outbound": {"Failure:": "Default failure:",
                 "Delivery:": "Default delivery:"},
}
DESCRIPTIONS = ("Meaning:", "Purpose:", "Role:")
RUN_CLAUSES = ("Invalid:", "Outcomes:", "No answer:")
PATH = re.compile(r"(?<![\w/.>-])/technical(?=/[a-z])")


def descriptions(text, left, where):
    """`Meaning:`, `Purpose:` and `Role:` of one item become a paragraph."""
    lines, out, i = text.split("\n"), [], 0
    while i < len(lines):
        if lines[i] not in DESCRIPTIONS or not lines[i + 1].startswith("- "):
            out.append(lines[i])
            i += 1
            continue
        j = i + 1
        while j < len(lines) and re.match(r"- |  ", lines[j]):
            j += 1
        items = [k for k in range(i + 1, j) if lines[k].startswith("- ")]
        if len(items) > 1:
            left.append(f"{where}: {lines[i]} has {len(items)} items: write one "
                        "paragraph, and a rule as a statement")
            out += lines[i:j]
        else:
            out += [line[2:] for line in lines[i + 1:j]]
        i = j
    return "\n".join(out)


def event(block, level, left, where):
    """An item of `Events:` becomes a sub-section."""
    tag = re.match(r"- \[([^\]]+)\] On ", block[0])
    if not tag:
        left.append(f"{where}: not read as an event: {block[0]}")
        return block
    name = tag[1]
    if name.startswith("!"):
        left.append(f"{where}/{name[1:]}: an event takes no `!`: it needs a test")
        name = name[1:]
    body = [line[2:] for line in block]
    body[0] = block[0][tag.end():]
    end = next(k for k, line in enumerate(body) if line.endswith(":"))
    if body[0] == "any of:":
        does = body.index("Does:")
        triggers, rest = body[1:does], body[does + 1:]
    else:
        triggers = ["- " + body[0]] + ["  " + line for line in body[1:end + 1]]
        triggers[-1] = triggers[-1][:-1]
        rest = body[end + 1:]
    while triggers and not triggers[-1]:
        triggers.pop()
    return [f"{level} {name}", "", "On:", *triggers, "", "Does:", *rest]


def events(text, level, left, where):
    out, lines, i, section = [], text.split("\n"), 0, ""
    while i < len(lines):
        if lines[i].startswith("## "):
            section = "/" + lines[i][3:]
        if lines[i] != "Events:":
            out.append(lines[i])
            i += 1
            continue
        i += 1
        blocks = []
        while i < len(lines) and not lines[i].startswith("#"):
            if lines[i].startswith("- "):
                blocks.append([])
            if blocks:
                blocks[-1].append(lines[i])
            i += 1
        for block in blocks:
            while block and not block[-1]:
                block.pop()
            out += event(block, level, left, where + section) + [""]
    return "\n".join(out).rstrip("\n") + "\n"


def defaults(text, kind):
    head, mark, rest = text.partition("\n## ")
    for old, new in DEFAULTS[kind].items():
        head = re.sub(rf"^{old}$", new, head, flags=re.M)
    return head + mark + rest


def state(text, domain, left, where):
    """The first section of a model.md is the state."""
    name = domain or "State"
    first = re.search(r"^## (.*)$", text, re.M)
    if first and first[1].lower().replace(" ", "-") == name.lower():
        return text
    left.append(f"{where}: no state: `Stores nothing.` is written, check it")
    section = f"## {name.replace('-', ' ').capitalize()}\n\nStores nothing.\n\n"
    at = first.start() if first else len(text)
    return text[:at] + section + text[at:]


def convert(path, docs, left):
    rel = path.relative_to(docs)
    folder = next((p for p in rel.parts[:-1] if p.startswith("_")), None)
    kind = re.split("-", (folder or rel.stem).lstrip("_"))[0]
    where = str(rel)
    text = PATH.sub("/common/technical", path.read_text())
    text = descriptions(text, left, where)
    if kind == "ui":
        text = events(text, "##" if folder else "###", left, where)
    if kind in DEFAULTS and (not folder or rel.stem == "general"):
        text = defaults(text, kind)
    if rel.name == "model.md":
        text = state(text, rel.parts[0] if len(rel.parts) > 1 else "", left, where)
    path.write_text(text)


def depend_on_common(readme, link):
    text = readme.read_text()
    if "[/common]" in text:
        return
    item = f"- [/common]({link}): how the software is built and tested.\n"
    if "\nDepends on:\n" in text:
        text = text.replace("\nDepends on:\n", "\nDepends on:\n" + item, 1)
    else:
        text = text.replace("\nDocuments:\n", f"\nDepends on:\n{item}\nDocuments:\n", 1)
    readme.write_text(text)


def runs_on(file):
    """Takes `Runs on:` out: it is about the operations of the top level."""
    text = file.read_text()
    clause = re.search(r"^Runs on:\n(?:(?:- |  ).*\n)+\n?", text, re.M)
    if not clause:
        return ""
    file.write_text(text.replace(clause[0], "", 1))
    return clause[0].rstrip("\n") + "\n"


def move_technical(docs, left):
    common = docs / "common"
    common.mkdir(exist_ok=True)
    for name in ("technical.md", "_technical"):
        if not (docs / name).exists() or (common / name).exists():
            continue
        (docs / name).rename(common / name)
        general = common / name if name.endswith(".md") else common / name / "general.md"
        runs = runs_on(general) if general.exists() else ""
        files = [common / name] if name.endswith(".md") else (common / name).glob("*.md")
        for file in files:
            text = re.sub(r"\A# .*?: ", "# Common: ", file.read_text())
            file.write_text(text)
            for path in re.findall(r"(?<![\w/.`>])/([a-z][\w-]*)/(?:model|operations|ui|api|outbound)\b", text):
                left.append(f"{file.relative_to(docs)}: names /{path}: a convention that "
                            "cites a domain goes to the top-level technical.md")
        top = docs / "README.md"
        text = top.read_text()
        item = re.search(r"^- \[_?technical(?:\.md|/)?\]\(.*\n(?:  .*\n)*", text, re.M)
        if item:
            top.write_text(text.replace(item[0], "", 1))
        if runs:
            software = re.match(r"# (.*?): ", top.read_text())[1]
            (docs / "technical.md").write_text(f"# {software}: technical\n\n{runs}")
            top.write_text(top.read_text().replace(
                "\nDocuments:\n", "\nDocuments:\n- [technical.md](technical.md): where "
                "its operations run.\n", 1))
        readme = common / "README.md"
        line = item[0] if item else f"- [{name}]({name}): how the software is built and tested.\n"
        if readme.exists():
            readme.write_text(readme.read_text().replace("\nDocuments:\n", "\nDocuments:\n" + line, 1))
        else:
            readme.write_text(f"# Common: index\n\nDocuments:\n{line}")
    depend_on_common(docs / "README.md", "common/README.md")
    for readme in sorted(docs.glob("[!_]*/README.md")):
        if readme.parent != common:
            depend_on_common(readme, "../common/README.md")


def citations(root, docs):
    files = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True,
                           text=True, check=True).stdout.split("\0")
    for name in filter(None, files):
        path = root / name
        if (path.is_relative_to(docs) or path.suffix == ".patch"
                or not ("test" in name or name.startswith("docs_future/"))
                or not path.is_file()):
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        new = PATH.sub("/common/technical", text)
        if new != text:
            path.write_text(new)
            print(f"{name}: paths rewritten")


def main():
    root = Path(sys.argv[1]).resolve()
    docs, left = root / "docs", []
    for path in sorted(docs.rglob("*.md")):
        if "_design" not in path.parts:
            convert(path, docs, left)
    move_technical(docs, left)
    citations(root, docs)
    print("\n".join(["Left to do:", *left] if left else ["Nothing left to do."]))


if __name__ == "__main__":
    main()
