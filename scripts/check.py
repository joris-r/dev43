#!/usr/bin/env python3
"""Dev43 script checks. Run from anywhere in the project: the checks
run in the project root, the nearest directory holding .dev43.toml or
docs/, up to the git root. A docs/ inside the folders declared by a
.dev43.toml above it does not count.

.dev43.toml, at the project root, declares where the specification and
the future features are, relative to the root; each key is optional:

  specification = "docs"          # the specification, docs/ below
  future = "docs_future"          # the future features, docs_future/ below

Below, docs/ and docs_future/ name these folders.

  check.py spec [--base <rev>]    [paths] [names] [form] [overlap] [depends]
                                  [reach] [outline] [tag-start]
                                  [not-testable] [open]
  check.py tests [<file or dir>...] [coverage]
  check.py open <feature> [<n>]   docs/ with the patches of the feature
                                  before n applied, and n.patch on top
  check.py save                   n.patch from the edits, docs/ restored,
                                  the later patches rebased
  check.py integrate <feature>    applies the feature's first patch to
                                  docs/ and deletes it
  check.py render <feature> [<out dir>] [--to <n>]   docs/ with the
                                  feature applied, up to n.patch, in a
                                  new temporary folder by default
  check.py render-legacy <feature> [<out dir>]   a feature in the
                                  `×`/`…` form of Dev43 4.12 applied,
                                  for the migration to 4.13

A feature is docs_future/<feature>/: its BACKLOG.md, and <n>.patch for
each increment n of its outline that changes docs/, each applying to
docs/ with the patches before it.

`--base` is the last commit before the increment (default: HEAD); it
sets which operations count as changed. `tests` reads the given files,
or by default every tracked or untracked file outside docs/ and
docs_future/ whose path contains "test".

Prints one line per finding and exits 1 if there is any.
"""
import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unicodedata
from pathlib import Path

DOCS = Path("docs")            # the specification, from the project root
FUTURE = Path("docs_future")   # the future features, from the project root
CONFIG = ".dev43.toml"

H1 = re.compile(r"^#\s")
H2 = re.compile(r"^##\s+(.*?)\s*$")
SUBHEAD = re.compile(r"^###+\s")
TAG = re.compile(r"^\s*(?:[-*]\s+|\d+(?:\.\d+)*\.?\s+)?\[(!?)([^\W_][\w-]*)\]")  # letters of any script; ! = no test
ITEM = re.compile(r"^\s*(?:[-*]|\d+(?:\.\d+)*\.?)\s")
CITE = re.compile(r"(?<![\w/.:~<>%-])/[a-z0-9][a-z0-9-]*(?:/[a-z0-9][a-z0-9-]*)*")
# A clause word on its own line: `Cases:`.
CLAUSE = re.compile(r"^([A-Z][A-Za-z -]*):\s*$")
# A case applying a shared rule: `[known] /operations/known applies.`
APPLIES = re.compile(r"^\s*(?:[-*]\s+|\d+(?:\.\d+)*\.?\s+)?\[[^\]]+\]\s+(/\S+?)\s+(?:applies|s'applique)\.?\s*$")
TITLE = re.compile(r"^#\s+(.+?):\s+(.+?)\s*$")
COMMENT = re.compile(r"<!--.*?-->")
INLINE_CODE = re.compile(r"`[^`]*`")
# The shapes of an increment of an outline that changes no specified behavior.
NO_SECTION_SHAPE = re.compile(r"`(?:code-only|tests-only|direct)`")
# A done increment of an outline keeps its number: `<n>. <Name> done`.
DONE = re.compile(r"^\s*\d+\.\s+[^:]*\sdone\.?\s*$")
ENTRY = re.compile(r"^(\d+)\.\s")
PATCH = re.compile(r"^(\d+)\.patch$")
CONFLICT = re.compile(r"^(?:<{7}|>{7})(?:\s|$)")
# The clause words of each document, in their order: those of the
# anonymous section, then those of a `##`. `Statements:` goes anywhere.
CLAUSES = {
    "readme": (["Depends on", "Documents"], []),
    "overview": (["Purpose", "Non-goals"], []),
    "technical": (["Stack", "Conventions", "Test levels", "Messages", "Audit"], []),
    "security": (["Assets"], ["Actors", "Threats"]),
    "model": ([], ["Meaning", "Fields", "Invariants", "Definitions", "Values"]),
    "operations": (["All operations", "Shared rules", "Initial state"],
                   ["Purpose", "HTTP", "Trigger", "Extends", "Inputs", "Cases", "Then"]),
    "ui": ([], ["Route", "Command", "Mockup", "Reads", "Shows", "Actions"]),
    "contents": (["Constraints"], ["Goal", "Structure", "Constraints", "Example"]),
    "design": ([], []),
    "scenarios": ([], ["Threat", "Start", "Steps"]),
}
# The marker of Dev43 4.11 for a statement no test cites, now a `!` tag;
# it may wrap onto the next line.
NOT_TESTABLE = re.compile(r"\(not\s+testable\)", re.IGNORECASE)

findings = []   # (check, file, line, message)


def report(check, origin, message):
    finding = (check, origin[0], origin[1], message)
    if finding not in findings:
        findings.append(finding)


def capture(run):
    """The findings of run(), kept apart from the others."""
    global findings
    saved, findings = findings, []
    try:
        run()
        return findings
    finally:
        findings = saved


GENERAL = "general"   # the segment of the anonymous section in a path


def slug(text):
    """Lowercase ASCII: accents removed, spaces to hyphens, rest dropped."""
    text = text.lower().replace("œ", "oe").replace("æ", "ae")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-z0-9 -]", "", text)
    return re.sub(r" +", "-", text.strip())


def strip_code(text, open_span):
    """Text outside inline code; a span may wrap onto the next line."""
    out, parts = [], text.split("`")
    for k, part in enumerate(parts):
        if not open_span:
            out.append(part)
        if k < len(parts) - 1:
            open_span = not open_span
    return " ".join(out), open_span


def is_fence(text):
    return text.lstrip().startswith("```")


# A tree maps a path relative to its root ("tasks/operations.md") to its
# lines, each a (text, origin) pair, origin being (file, line number).

def read_lines(path, label=None):
    text = path.read_text(encoding="utf-8")
    return [(t, (label or path.as_posix(), n)) for n, t in enumerate(text.splitlines(), 1)]


def md_files(root):
    for p in sorted(root.rglob("*.md")):
        if "_design" not in p.relative_to(root).parts[:-1]:
            yield p


def section_file(rel):
    """Whether a document is a file of a folder of one kind, and so one
    section; `general.md` there is the anonymous section."""
    return any(x.startswith("_") for x in rel.split("/")[:-1])


def file_section(rel, lines):
    """The name of the section a file of a folder of one kind holds: the
    role of its title, else its file name; None for `general.md`."""
    stem = rel.rsplit("/", 1)[-1][:-3]
    if not section_file(rel) or stem == GENERAL:
        return None
    first = next((t for t, _ in lines if t.strip()), "")
    m = TITLE.match(first)
    return m.group(2) if m else stem


def doc_parts(rel):
    """The domain, document kind and path of a document: a folder of one
    kind of document starts with `_`, and each of its files is a `##`
    section of that kind, its path dropping the `_`
    (`tasks/_scenarios/checkout.md` is in /tasks, kind scenarios, at
    /tasks/scenarios/checkout, as `## Checkout` of `tasks/scenarios.md`)."""
    parts = rel[:-3].split("/")
    k = next((k for k, x in enumerate(parts) if x.startswith("_")), len(parts) - 1)
    domain = "/".join(parts[:k])
    kind = parts[k].lstrip("_").lower()
    base = "/" + "/".join(parts[:k] + [kind] + parts[k + 1:]).lower()
    return domain, kind, base


class Tree(dict):
    """A tree, and the paths of all the files of its folder."""
    files = frozenset()


def load_tree(root, label=None):
    """A tree from a folder; its origins start with label instead, if given."""
    tree = Tree()
    if not root.is_dir():
        return tree
    for p in md_files(root):
        rel = p.relative_to(root).as_posix()
        tree[rel] = read_lines(p, f"{label}/{rel}" if label else None)
    tree.files = frozenset(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    return tree


def tree_from_git(rev):
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", rev, "--", str(DOCS)],
                         capture_output=True, text=True)
    tree = {}
    if out.returncode:
        return tree
    for name in out.stdout.splitlines():
        rel = Path(name).relative_to(DOCS)
        if not name.endswith(".md") or "_design" in rel.parts[:-1]:
            continue
        show = subprocess.run(["git", "show", f"{rev}:./{name}"], capture_output=True, text=True)
        if show.returncode == 0:
            tree[rel.as_posix()] = [(t, (name, n)) for n, t in
                                    enumerate(show.stdout.splitlines(), 1)]
    return tree


# Features as patches. The git commands run at the git root, where
# DOCS_GIT is the path of docs/; a temporary index holds each tree, so
# that the human's index stays untouched.

TOP = None        # the git root
DOCS_GIT = "docs"  # docs/ from the git root
PREFIX = ""       # the project from the git root, "" or "<dir>/"; a patch
                  # holds paths from the project


def git(*args, index=None, data=None, check=True):
    env = dict(os.environ)
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    out = subprocess.run(["git", *args], cwd=TOP, env=env, capture_output=True,
                         input=data.encode() if isinstance(data, str) else data)
    if check and out.returncode:
        sys.exit(f"git {' '.join(args)}: {out.stderr.decode(errors='replace').strip()}")
    return out


def need_git():
    if TOP is None:
        sys.exit("Features need git: no git repository here.")


class TempIndex:
    """A temporary git index, read from a tree."""

    def __init__(self, tree):
        self.dir = tempfile.mkdtemp(prefix="dev43-index-")
        self.path = Path(self.dir) / "index"
        git("read-tree", tree, index=self.path)

    def __enter__(self):
        return self.path

    def __exit__(self, *exc):
        shutil.rmtree(self.dir, ignore_errors=True)


def worktree_tree():
    """The tree of HEAD with docs/ as it is in the worktree."""
    with TempIndex("HEAD") as index:
        git("add", "-A", "--", DOCS_GIT, index=index)
        return git("write-tree", index=index).stdout.decode().strip()


def apply_args(patch):
    return [f"--directory={PREFIX}"] * bool(PREFIX) + [str(patch.resolve())]


def tree_with(tree, patch):
    """The tree with the patch applied, or None if it does not apply."""
    with TempIndex(tree) as index:
        if git("apply", "--cached", *apply_args(patch), index=index, check=False).returncode:
            if git("apply", "--cached", "--3way", *apply_args(patch), index=index,
                   check=False).returncode:
                return None
        out = git("write-tree", index=index, check=False)
        return out.stdout.decode().strip() if out.returncode == 0 else None


def diff_trees(a, b):
    return git("diff-tree", "-p", "--binary", "--full-index", *[f"--relative={PREFIX}"] * bool(PREFIX),
               a, b, "--", DOCS_GIT).stdout


def patches(feature):
    """The patches of a feature, by increment number."""
    out = {}
    for p in feature.iterdir() if feature.is_dir() else []:
        m = PATCH.match(p.name)
        if m and p.is_file():
            out[int(m.group(1))] = p
    return dict(sorted(out.items()))


def stack(feature, base, upto=None):
    """[(n, patch, tree after it)], in order, stopping at the first patch
    that does not apply, whose tree is None."""
    out = []
    for n, patch in patches(feature).items():
        if upto is not None and n > upto:
            break
        base = tree_with(base, patch)
        out.append((n, patch, base))
        if base is None:
            break
    return out


def docs_files(tree=None):
    """The files of docs/ in the tree, or in the worktree as git sees them."""
    args = (["ls-tree", "-r", "--name-only", tree] if tree
            else ["ls-files", "-co", "--exclude-standard"])
    return set(git(*args, "--", DOCS_GIT).stdout.decode().splitlines())


def set_docs(tree):
    """Writes docs/ of the tree into the worktree; the index stays."""
    keep = docs_files(tree)
    for name in docs_files() - keep:
        (TOP / name).unlink(missing_ok=True)
    with TempIndex(tree) as index:
        git("checkout-index", "-f", "--stdin", index=index, data="\n".join(sorted(keep)) + "\n")
    for d in sorted((TOP / DOCS_GIT).rglob("*"), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()


def apply_worktree(patch):
    """Applies the patch to docs/ in the worktree: cleanly, else with
    conflict markers, else its hunks that apply, the rest in .rej files.
    Returns how."""
    p = apply_args(patch)
    if git("apply", *p, check=False).returncode == 0:
        return "applied"
    with TempIndex(worktree_tree()) as index:
        git("update-index", "-q", "--refresh", index=index, check=False)
        if git("apply", "--3way", *p, index=index, check=False).returncode == 0:
            return "applied by a 3-way merge"
        if any(CONFLICT.match(t) for f in docs_files() if (TOP / f).is_file()
               for t in read_text(TOP / f).splitlines()):
            return "applied with conflict markers to resolve"
    git("apply", "--reject", *p, check=False)
    return "applied in part: the hunks that failed are in .rej files beside their files"


def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return ""


def extract(tree, dest):
    """docs/ of the tree, written into dest."""
    data = git("archive", "--format=tar", tree, "--", DOCS_GIT).stdout
    with tempfile.TemporaryDirectory(prefix="dev43-tree-") as tmp:
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            tar.extractall(tmp, filter="data")
        src = Path(tmp) / DOCS_GIT
        if src.is_dir():
            shutil.copytree(src, dest, dirs_exist_ok=True)


def load_git_tree(tree, label):
    with tempfile.TemporaryDirectory(prefix="dev43-docs-") as tmp:
        extract(tree, tmp)
        return load_tree(Path(tmp), label)


def marker():
    return TOP / git("rev-parse", "--git-path", "dev43-open").stdout.decode().strip()


def feature_dir(name):
    feature = Path(name)
    if not feature.is_dir() or feature.resolve().parent != FUTURE.resolve():
        feature = FUTURE / Path(name).name
    return feature


def cmd_open(args):
    need_git()
    if marker().exists():
        sys.exit(f"A feature is open: {json.loads(marker().read_text())['feature']}. "
                 "Save it first.")
    feature = feature_dir(args.feature)
    if not (feature / "BACKLOG.md").exists():
        sys.exit(f"No feature {args.feature} in {FUTURE}/.")
    numbers = list(patches(feature))
    n = args.n if args.n is not None else (numbers[0] if numbers else 1)
    base = worktree_tree()
    tree = base
    for k, patch, tree in stack(feature, base, n - 1):
        if tree is None:
            sys.exit(f"{patch.as_posix()} does not apply: open {k} first.")
    set_docs(tree)
    patch = feature / f"{n}.patch"
    how = apply_worktree(patch) if patch.exists() else "new"
    marker().write_text(json.dumps({"feature": feature.as_posix(), "n": n,
                                    "base": base, "start": tree}))
    print(f"Opened {patch.as_posix()} ({how}) on {DOCS}/ with the patches before it. "
          f"Edit {DOCS}/, then run save.")


def cmd_save(args):
    need_git()
    if not marker().exists():
        sys.exit("No feature is open.")
    state = json.loads(marker().read_text())
    feature, n = Path(state["feature"]), state["n"]
    left = [f for f in docs_files() if f.endswith(".rej")
            or any(CONFLICT.match(t) for t in read_text(TOP / f).splitlines())]
    if left:
        sys.exit("Resolve first: " + ", ".join(sorted(left)))
    end = worktree_tree()
    patch = feature / f"{n}.patch"
    diff = diff_trees(state["start"], end)
    if diff:
        patch.write_bytes(diff)
    else:
        patch.unlink(missing_ok=True)
    set_docs(state["base"])
    marker().unlink()
    print(f"Saved {patch.as_posix()}" + ("" if diff else ": empty, removed") + f"; {DOCS}/ restored.")
    for k, later in patches(feature).items():
        if k <= n:
            continue
        tree = tree_with(end, later)
        if tree is None:
            print(f"{later.as_posix()} no longer applies: open {k} and fix it.")
            break
        later.write_bytes(diff_trees(end, tree))
        end = tree


def cmd_integrate(args):
    need_git()
    if marker().exists():
        sys.exit("A feature is open. Save it first.")
    feature = feature_dir(args.feature)
    ps = patches(feature)
    if not ps:
        sys.exit(f"{feature.as_posix()} has no patch.")
    n, patch = next(iter(ps.items()))
    how = apply_worktree(patch)
    patch.unlink()
    print(f"Integrated {patch.as_posix()} into {DOCS}/ ({how}), and deleted it.")


def cmd_render(args):
    need_git()
    feature = feature_dir(args.feature)
    if not feature.is_dir():
        sys.exit(f"No feature {args.feature} in {FUTURE}/.")
    out = new_out(args.out, feature)
    tree = worktree_tree()
    for k, patch, tree in stack(feature, tree, args.to):
        if tree is None:
            sys.exit(f"{patch.as_posix()} does not apply.")
    extract(tree, out)
    print(f"Rendered {feature.as_posix()}" + (f" up to {args.to}.patch" if args.to else "")
          + f" in {out}")


def new_out(out, feature):
    if out:
        out = Path(out)
        if out.exists() and any(out.iterdir()):
            sys.exit(f"{out} is not empty.")
        return out
    return Path(tempfile.mkdtemp(prefix=f"dev43-{feature.name}-"))


# A feature in the `×`/`…` form of 4.12, applied to docs/, for the
# migration to 4.13.

def section_end(lines, pos):
    for k in range(pos + 1, len(lines)):
        if H2.match(lines[k][0]):
            return k
    return len(lines)


def find(lines, pos, pred):
    for k in range(pos + 1, section_end(lines, pos)):
        if pred(lines[k][0]):
            return k
    return None


def apply_feature(base, feature_dir):
    tree = {k: list(v) for k, v in base.items()}
    for path in md_files(feature_dir):
        rel = path.relative_to(feature_dir).as_posix()
        if rel == "BACKLOG.md":
            continue
        cur = tree.setdefault(rel, [])
        pos, fence = -1, False   # fence: inside a code block the patch adds
        blank = None   # a blank line is added only before an added line
        for raw, origin in read_lines(path):
            text = raw.rstrip()
            if not text and not fence:
                blank = blank or (raw, origin)
                continue
            pending, blank = blank, None
            if text.startswith("×") and H2.match(text[1:].strip()):
                content = text[1:].strip()
                k = next((k for k, (t, _) in enumerate(cur) if t.rstrip() == content), None)
                if k is None:
                    report("overlap", origin, f"removed section not found in {DOCS}/")
                    continue
                del cur[k:section_end(cur, k)]
                pos = k - 1
            elif text.startswith("×"):
                content = text[1:].strip()
                k = find(cur, pos, lambda t: t.strip() == content)
                if k is None:
                    report("overlap", origin, f"removed line not found in {DOCS}/")
                    continue
                del cur[k]
                pos = k - 1
            elif text.endswith("…") and not fence:
                prefix = text[:-1].strip()
                k = find(cur, pos, lambda t: t.strip().startswith(prefix))
                if k is None:
                    report("overlap", origin, f"context line not found in {DOCS}/")
                    continue
                pos = k
            elif H1.match(text) and any(t.strip() == text for t, _ in cur):
                pos = next(k for k, (t, _) in enumerate(cur) if t.strip() == text)
            elif H2.match(text):
                k = next((k for k, (t, _) in enumerate(cur) if t.rstrip() == text), None)
                if k is None:
                    k = section_end(cur, pos)
                    cur.insert(k, (raw, origin))
                pos = k
            elif not fence and SUBHEAD.match(text) and find(cur, pos, lambda t: t.rstrip() == text) is not None:
                pos = find(cur, pos, lambda t: t.rstrip() == text)
            else:
                if pending and not fence:
                    cur.insert(pos + 1, pending)
                    pos += 1
                fence ^= is_fence(text)
                cur.insert(pos + 1, (raw, origin))
                pos += 1
    return tree


# Indexing a tree.

class Index:
    def __init__(self, tree):
        self.tree = tree
        self.targets = set()
        self.defined = {}    # path of a section or a tag: its origin
        self.domains = set()
        self.sections = []   # (domain, document kind, name, slug, origin, section path)
        self.tags = []       # (path, origin, statement, document kind, no test)
        self.cites = []      # (path, origin, file rel)
        self.depends = {}    # domain -> [(path, origin)]
        self.extends = []    # (domain, extended path, own path, origin)
        self.triggers = set()  # paths of the operations with a Trigger:
        self.mockups = []    # (file from the root, origin)
        for rel, lines in tree.items():
            domain, kind, base = doc_parts(rel)
            if domain:
                parts = domain.split("/")
                for i in range(1, len(parts) + 1):
                    self.domains.add("/".join(parts[:i]))
            self.parse(rel, domain, kind, base, lines)
        for d in self.domains:
            self.targets.add("/" + d)

    def define(self, path, origin):
        """A path of a section or a tag, defined once: the files of a
        folder of one kind share its paths."""
        if path in self.defined:
            first = self.defined[path]
            report("paths", origin, f"{path} is already defined at {first[0]}:{first[1]}")
            return
        self.defined[path] = origin
        self.targets.add(path)

    def parse(self, rel, domain, stem, base, lines):
        section, seen, code, span, clause = file_section(rel, lines), {}, False, False, None
        if section_file(rel):
            self.targets.add(base.rsplit("/", 1)[0])
            sec_path = base
            if section is not None:
                self.sections.append((domain, stem, section, slug(section), lines[0][1], sec_path))
            self.define(sec_path, lines[0][1])
        else:
            self.targets.add(base)
            sec_path = base + "/" + GENERAL
            self.targets.add(sec_path)
        folder = rel.rsplit("/", 1)[0] + "/" if "/" in rel else ""
        prose = []   # (text outside code, origin), for NOT_TESTABLE across lines
        for i, (text, origin) in enumerate(lines):
            if is_fence(text):
                code, span = not code, False
                continue
            if code:
                continue
            if not text.strip() or text.startswith("#"):
                span = False
            prose.append((strip_code(text, span)[0], origin))
            m = H2.match(text)
            if m and section_file(rel):
                continue   # reported by [form]
            if m:
                section, sec_path, seen, clause = m.group(1), base + "/" + slug(m.group(1)), {}, None
                if slug(section) == GENERAL:
                    report("paths", origin, f"section {section} takes the path {sec_path} "
                           "of the anonymous section; rename it")
                self.define(sec_path, origin)
                self.sections.append((domain, stem, section, slug(section), origin, sec_path))
                continue
            plain, span = strip_code(text, span)
            m = CLAUSE.match(text)
            if m:
                clause = m.group(1)
                if clause == "Trigger" and stem == "operations" and section:
                    self.triggers.add(sec_path)
                continue
            if clause == "Depends on" and stem == "readme" and not section:
                self.depends.setdefault(domain, []).extend(
                    (c, origin) for c in CITE.findall(INLINE_CODE.sub("", text)))
                continue
            if clause == "Extends" and stem == "operations" and section:
                for c in CITE.findall(plain):
                    self.extends.append((domain, c, sec_path, origin))
            if clause == "Mockup" and stem == "ui" and section:
                self.mockups.extend((folder + f, origin) for f in re.findall(r"`([^`]+)`", text))
            for c in CITE.findall(plain):
                self.cites.append((c, origin, rel))
            m = TAG.match(text)
            if m and m.group(2) == m.group(2).lower():
                tag = slug(m.group(2))
                if tag in seen:
                    report("paths", origin, f"tag [{m.group(2)}] already used in this section, line {seen[tag][1]}")
                    continue
                seen[tag] = origin
                if text[m.end():].lstrip().startswith("["):
                    report("tag-start", origin, f"tag [{m.group(2)}] is followed by a bracket; start the statement with a word")
                path = sec_path + "/" + tag
                self.define(path, origin)
                self.tags.append((path, origin, self.statement(lines, i), stem, m.group(1) == "!"))
        self.not_testable(prose)

    @staticmethod
    def not_testable(prose):
        joined = "\n".join(t for t, _ in prose)
        for m in NOT_TESTABLE.finditer(joined):
            origin = prose[joined.count("\n", 0, m.start())][1]
            report("not-testable", origin, "(not testable) is left; start the tag with ! instead")

    @staticmethod
    def statement(lines, i):
        out = [lines[i][0]]
        for text, _ in lines[i + 1:]:
            if not text.strip() or ITEM.match(text) or text.startswith("#"):
                break
            out.append(text)
        return " ".join(t.strip() for t in out)

    def domain_of(self, path):
        segs = path.strip("/").split("/")
        for n in range(len(segs), 0, -1):
            d = "/".join(segs[:n])
            if d in self.domains:
                return d
        return ""

    def deps(self, domain):
        return [self.domain_of(c) or c.strip("/") for c, _ in self.depends.get(domain, [])]


# spec

def check_paths(index):
    for path, origin, rel in index.cites:
        if path not in index.targets:
            report("paths", origin, f"{path} does not resolve")
    for path, origin in index.mockups:
        if os.path.normpath(path) not in index.tree.files:
            report("paths", origin, f"mockup {path} does not exist")


def check_no_future_in_docs():
    needles = {FUTURE.as_posix(), FUTURE.name + "/"}
    for rel, lines in load_tree(DOCS).items():
        for text, origin in lines:
            if any(n in text for n in needles):
                report("paths", origin, f"{DOCS}/ cites {FUTURE}/")


def check_form(index):
    """Every document: its title from its path, then sections holding only
    clauses of its words, in order, each once, each followed by a list."""
    ui = {s for _, stem, _, s, _, _ in index.sections if stem == "ui"}
    for rel, lines in index.tree.items():
        domain, kind, _ = doc_parts(rel)
        if kind in CLAUSES:   # a document the Layout does not list is not checked
            form_title(rel, domain, kind, lines)
            form_sections(kind, lines, ui, rel)
    # a kind is in one form: <kind>.md or _<kind>/, never both
    split = {rel.rsplit("/", 1)[0] for rel in index.tree if section_file(rel)}
    for rel, lines in index.tree.items():
        folder, _, name = rel.rpartition("/")
        twin = (folder + "/" if folder else "") + "_" + name[:-3]
        if twin in split:
            report("form", (lines[0][1][0] if lines else rel, 1),
                   f"{name} and {twin}/ both hold the kind; keep one form")


def form_title(rel, domain, kind, lines):
    first = next(((t, o) for t, o in lines if t.strip()), None)
    if first is None:
        return
    text, origin = first
    stem = rel.rsplit("/", 1)[-1][:-3]
    role = "index" if stem.lower() == "readme" else stem
    m = TITLE.match(text)
    if not m or (domain and slug(m.group(1)) != slug(domain.split("/")[-1])) or slug(m.group(2)) != slug(role):
        name = domain.split("/")[-1].capitalize() if domain else "<software>"
        report("form", origin, f"the title is not `# {name}: {'UI' if role == 'ui' else role}`")


def form_sections(kind, lines, ui, rel=""):
    words = CLAUSES[kind]
    section, origin, clause, used, code, comment = file_section(rel, lines), None, None, [], False, False
    if section is not None:
        origin = lines[0][1]
        if kind == "design" and slug(section) not in ui:
            report("form", origin, f"design section {section} names no element of a ui.md")
    pending = None   # a clause word not yet followed by its list

    def close():
        if pending:
            report("form", pending[1], f"{pending[0]}: has no list")
        if kind == "operations" and section and "Cases" not in used:
            report("form", origin, f"operation {section} has no Cases:")
        if kind == "model" and "Values" in used and set(used) & {"Fields", "Invariants", "Definitions"}:
            report("form", origin, f"{section}: Values: comes alone after Meaning:")

    for text, o in lines:
        if is_fence(text):
            code = not code
            if not text.startswith((" ", "\t")):
                report("form", o, "a code block outside a list")
            continue
        if code:
            continue
        if comment:
            comment = "-->" not in text
            continue
        if "<!--" in COMMENT.sub("", text):
            comment, text = True, text[:text.index("<!--")]
        text = COMMENT.sub("", text).rstrip()
        if not text or H1.match(text):
            continue
        m = H2.match(text)
        if m and section_file(rel):
            report("form", o, "a ## heading; a file of a folder of one kind is one section")
            continue
        if m:
            close()
            section, origin, clause, used, pending = m.group(1), o, None, [], None
            if kind == "design" and slug(section) not in ui:
                report("form", o, f"design section {section} names no element of a ui.md")
            continue
        if SUBHEAD.match(text):
            report("form", o, "a ### heading; a document has only ## sections")
            continue
        if ITEM.match(text):
            if clause is None:
                report("form", o, "a list outside a clause")
            pending = None
            continue
        if text.startswith((" ", "\t")):
            continue   # the rest of an item
        m = CLAUSE.match(text)
        if not m:
            report("form", o, "a line outside a list is a clause word on its own line, `Cases:`")
            continue
        if pending:
            report("form", pending[1], f"{pending[0]}: has no list")
        word, allowed = m.group(1), words[0] if section is None else words[1]
        pending, clause = (word, o), word
        if word in used:
            report("form", o, f"{word}: twice in this section")
        elif word != "Statements" and word not in allowed:
            where = "the anonymous section" if section is None else "a section"
            report("form", o, f"{word}: is no clause of {where} of {kind}; "
                   f"its clauses: {', '.join(allowed + ['Statements'])}")
        elif word != "Statements":
            last = [w for w in used if w in allowed]
            if last and allowed.index(word) < allowed.index(last[-1]):
                report("form", o, f"{word}: comes before {last[-1]}:")
        used.append(word)
    close()


def check_names(index):
    by_slug = {}
    for domain, stem, name, s, origin, _ in index.sections:
        by_slug.setdefault(s, {}).setdefault(name, origin)
    for s, names in by_slug.items():
        if len(names) > 1:
            for name, origin in names.items():
                others = ", ".join(f'"{n}"' for n in names if n != name)
                report("names", origin, f'section "{name}" also named {others}')


def check_depends(index):
    for d, deps in index.depends.items():
        for c, origin in deps:
            if c.strip("/") not in index.domains:
                report("depends", origin, f"{c} is not a domain")
    for path, origin, rel in index.cites:
        if rel in ("BACKLOG.md", "security.md"):   # the outline and the threat model span the domains
            continue
        own = doc_parts(rel)[0]
        target = index.domain_of(path)
        if target and target != own and target not in index.deps(own):
            report("depends", origin, f"{path}: /{own or '(top level)'} does not declare /{target}")
    state = {}

    def visit(d, trail):
        state[d] = 1
        for e in index.deps(d):
            if state.get(e) == 1:
                cycle = " -> ".join("/" + x for x in trail[trail.index(e):] + [e]) if e in trail else "/" + e
                report("depends", index.depends[d][0][1], f"dependency cycle: {cycle}")
            elif e in index.domains and not state.get(e):
                visit(e, trail + [e])
        state[d] = 2

    for d in sorted(index.domains):
        if not state.get(d):
            visit(d, [d])
    for domain, path, own, origin in index.extends:
        target = index.domain_of(path)
        ok = (path in index.targets and target and target in index.deps(domain)
              and path.startswith(f"/{target}/operations/"))
        if not ok:
            report("depends", origin, f"Extends: {path} is not an operation of a declared domain")


def check_reach(index):
    run = {c for c, _, rel in index.cites if rel.split("/")[-1] == "ui.md"}
    if not any(rel.split("/")[-1] == "ui.md" for rel in index.tree):
        return
    ops = {}
    for domain, stem, name, s, origin, _ in index.sections:
        if stem == "operations":
            ops["/" + (domain + "/" if domain else "") + "operations/" + s] = origin
    reached = {p for p in ops
               if p in index.triggers or any(c == p or c.startswith(p + "/") for c in run)}
    extended = {own: path for _, path, own, _ in index.extends}
    while True:  # an extension runs whenever the operation it extends does
        more = {own for own, path in extended.items() if path in reached} - reached
        if not more:
            break
        reached |= more
    for path, origin in ops.items():
        if path in reached:
            continue
        report("reach", origin, f"{path} is run by no ui.md, extends no reached operation and has no Trigger:")


def check_outline(feature):
    """Every patch is an increment of the outline, not done; an increment
    without a patch names its shape or is done."""
    backlog = feature / "BACKLOG.md"
    if not backlog.exists():
        report("outline", (feature.as_posix(), 0), "the feature has no BACKLOG.md")
        return
    entries, inside = {}, False
    for text, origin in read_lines(backlog):
        if text.startswith("#"):
            inside = bool(re.match(r"^##\s+Outline\s*$", text))
            continue
        m = ENTRY.match(text) if inside else None
        if m:
            entries[int(m.group(1))] = [text, origin]
        elif inside and entries and text.strip():
            entries[max(entries)][0] += " " + text.strip()
    ps = patches(feature)
    for n, (text, origin) in entries.items():
        done = DONE.match(text)
        if done and n in ps:
            report("outline", origin, f"increment {n} is done, but {n}.patch remains")
        elif not done and n not in ps and not NO_SECTION_SHAPE.search(text):
            report("outline", origin, f"increment {n} has no patch and no shape")
    for n, patch in ps.items():
        if n not in entries:
            report("outline", (patch.as_posix(), 0), f"no increment {n} in the outline")


def dependents(index, domain):
    out = set()
    for d in index.domains:
        stack, seen = [d], set()
        while stack:
            x = stack.pop()
            for e in index.deps(x):
                if e not in seen:
                    seen.add(e)
                    stack.append(e)
        if (domain in seen or not domain) and d != domain:
            out.add("/" + d)
    return sorted(out)


def operations(tree):
    out = {}
    for rel, lines in tree.items():
        domain, kind, base = doc_parts(rel)
        if kind != "operations":
            continue
        if section_file(rel):   # one section, the whole file
            body = "\n".join(t for t, _ in lines if not H1.match(t)).strip()
            if body:
                out[base] = (domain, body)
            continue
        name, body = "", []   # "": the anonymous section, which applies to every operation
        for text, _ in lines + [("## ", None)]:
            if H1.match(text):
                continue
            m = H2.match(text) if text != "## " else True
            if m:
                if name is not None and "\n".join(body).strip():
                    out[base + "/" + (slug(name) if name else GENERAL)] = (domain, "\n".join(body).strip())
                name, body = (m.group(1) if m is not True else None), []
            elif name is not None:
                body.append(text)
    return out


def list_changes(label, index, before, after):
    lines = []
    for path, (domain, body) in sorted(after.items()):
        if before.get(path, (None, None))[1] == body:
            continue
        deps = dependents(index, domain) if domain else ["every domain"]
        ext = sorted(own for _, p, own, _ in index.extends if p == path)
        lines.append(f"  {path}: dependents {', '.join(deps) or 'none'}; "
                     f"extensions {', '.join(ext) or 'none'}")
    if lines:
        print(f"Changed operations, {label}:")
        print("\n".join(lines))


def spec_checks(tree):
    """The index of a tree, and the findings of its checks."""
    held = {}

    def run():
        index = held["index"] = Index(tree)
        check_paths(index)
        check_names(index)
        check_form(index)
        check_depends(index)
        check_reach(index)
    found = capture(run)
    return held["index"], found


def cmd_spec(args):
    docs = load_tree(DOCS)
    index, found = spec_checks(docs)
    findings.extend(found)
    check_no_future_in_docs()
    base_ops = operations(tree_from_git(args.base))
    list_changes(f"{DOCS}/ since {args.base}", index, base_ops, operations(docs))
    if TOP is not None and marker().exists():
        state = json.loads(marker().read_text())
        report("open", (state["feature"], 0),
               f"increment {state['n']} is open in {DOCS}/: run save before any commit")
    if not FUTURE.is_dir():
        return
    features = sorted(p for p in FUTURE.iterdir() if p.is_dir())
    if features:
        need_git()
        base = worktree_tree()
    for feature in features:
        check_outline(feature)
        tree, ops, known = base, operations(docs), {key(f) for f in found}
        last = index
        for n, patch, tree in stack(feature, base):
            if tree is None:
                report("overlap", (patch.as_posix(), 0),
                       f"does not apply to {DOCS}/ with the patches before it")
                break
            applied = load_git_tree(tree, DOCS.as_posix())
            last, step = spec_checks(applied)
            for f in step:   # only what the patch brings
                if key(f) not in known:
                    report(f[0], (f"{patch.as_posix()}: {f[1]}", f[2]), f[3])
            known = {key(f) for f in step}
            after = operations(applied)
            list_changes(f"{patch.as_posix()}", last, ops, after)
            ops = after
        backlog = feature / "BACKLOG.md"
        if backlog.exists():
            span = False
            for text, origin in read_lines(backlog):
                if not text.strip() or text.startswith("#"):
                    span = False
                plain, span = strip_code(text, span)
                for c in CITE.findall(plain):
                    if c not in last.targets and c not in index.targets:
                        report("paths", origin, f"{c} does not resolve")


def key(finding):
    """A finding without its line number, which a patch shifts."""
    return finding[0], finding[1], finding[3]


def tidy(lines):
    """One blank line before a heading and between paragraphs, outside code."""
    out, fence = [], False
    for t in lines:
        if not fence and not t.strip() and (not out or not out[-1].strip()):
            continue
        if not fence and t.startswith("#") and out and out[-1].strip():
            out.append("")
        fence ^= is_fence(t)
        out.append(t.rstrip())
    while out and not out[-1].strip():
        out.pop()
    return "".join(t + "\n" for t in out)


def cmd_render_legacy(args):
    feature = feature_dir(args.feature)
    if not feature.is_dir():
        sys.exit(f"No feature {args.feature} in {FUTURE}/.")
    out = new_out(args.out, feature)
    if DOCS.is_dir():
        shutil.copytree(DOCS, out, dirs_exist_ok=True)
    for rel in load_tree(DOCS):
        (out / rel).unlink()
    for rel, lines in apply_feature(load_tree(DOCS), feature).items():
        if lines:
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            (out / rel).write_text(tidy([t for t, _ in lines]), encoding="utf-8")
    for p in sorted(feature.rglob("*")):   # a mockup of the feature replaces the whole file
        rel = p.relative_to(feature)
        if p.is_file() and "_design" in rel.parts[:-1]:
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, out / rel)
    print(f"Rendered {feature.as_posix()} in {out}")


# tests

def default_test_files():
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"],
                         capture_output=True, text=True).stdout.splitlines()
    skip = (DOCS.as_posix() + "/", FUTURE.as_posix() + "/")
    return [Path(p) for p in out if not p.startswith(skip) and "test" in p.lower()]


def expand(paths):
    for p in paths:
        p = Path(p)
        if p.is_dir():
            yield from (f for f in sorted(p.rglob("*")) if f.is_file())
        elif p.is_file():
            yield p


def cmd_tests(args):
    index = Index(load_tree(DOCS))
    known = set(index.domains) | {t.strip("/").split("/")[0] for t in index.targets}
    cited = set()
    for f in expand(args.files) if args.files else default_test_files():
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for n, text in enumerate(lines, 1):
            for c in CITE.findall(text):
                if c.strip("/").split("/")[0] not in known:
                    continue
                if c in index.targets:
                    cited.add(c)
                else:
                    report("coverage", (f.as_posix(), n), f"{c} does not resolve")
    # a shared rule applied by cases is covered by their tests
    applied = {m.group(1) for _, _, stmt, _, _ in index.tags if (m := APPLIES.match(stmt))}
    for path, origin, stmt, stem, untested in index.tags:   # a threat is covered by its mitigation
        if untested and path in cited:
            report("coverage", origin, f"{path} has a test; drop the ! of its tag")
        elif stem != "security" and path not in cited | applied and not untested:
            report("coverage", origin, f"{path} has no test")
    for domain, stem, name, s, origin, path in index.sections:
        if stem == "scenarios" and path not in cited:
            report("coverage", origin, f"scenario {path} has no test")


def read_config(root):
    """The folders declared by root/.dev43.toml, checked."""
    path = root / CONFIG
    try:
        import tomllib
    except ImportError:
        sys.exit(f"{path}: reading it needs Python 3.11 or later.")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, OSError, UnicodeDecodeError) as e:
        sys.exit(f"{path}: {e}")
    folders = {"specification": DOCS, "future": FUTURE}
    for k, v in data.items():
        if k not in folders:
            sys.exit(f"{path}: unknown key {k}; the keys are {', '.join(folders)}.")
        p = Path(v) if isinstance(v, str) else None
        if (p is None or p.is_absolute() or ".." in p.parts
                or not (root / p).resolve().is_relative_to(root) or (root / p).resolve() == root):
            sys.exit(f"{path}: {k} must be a folder below the project root, given as a relative path.")
        folders[k] = Path((root / p).resolve().relative_to(root).as_posix())
    spec, future = (root / folders["specification"]), (root / folders["future"])
    if spec.is_relative_to(future) or future.is_relative_to(spec):
        sys.exit(f"{path}: specification and future must be two separate folders.")
    return folders["specification"], folders["future"]


def project_root():
    """The project root and its folders: the nearest directory holding
    .dev43.toml or docs/, from here up to the git root; a docs/ inside a
    folder declared by a .dev43.toml above it does not count."""
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True)
    top = Path(out.stdout.strip()).resolve() if out.returncode == 0 else None
    here = Path.cwd().resolve()
    dirs = [here]
    for d in here.parents:
        if dirs[-1] == top:
            break
        dirs.append(d)
    declared = []   # the folders declared above, by the nearest .dev43.toml
    for d in reversed(dirs):
        if (d / CONFIG).is_file():
            declared = [d / f for f in read_config(d)]
    for root in dirs:
        if (root / CONFIG).is_file():
            return (root, *read_config(root))
        if (root / DOCS).is_dir() and not any((root / DOCS).is_relative_to(f) for f in declared):
            return root, DOCS, FUTURE
    sys.exit(f"No specification: no {CONFIG} or {DOCS}/ in {here} or above it.")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    spec = sub.add_parser("spec")
    spec.add_argument("--base", default="HEAD")
    tests = sub.add_parser("tests")
    tests.add_argument("files", nargs="*")
    opened = sub.add_parser("open")
    opened.add_argument("feature")
    opened.add_argument("n", nargs="?", type=int)
    sub.add_parser("save")
    integrate = sub.add_parser("integrate")
    integrate.add_argument("feature")
    render = sub.add_parser("render")
    render.add_argument("feature")
    render.add_argument("out", nargs="?")
    render.add_argument("--to", type=int)
    legacy = sub.add_parser("render-legacy")
    legacy.add_argument("feature")
    legacy.add_argument("out", nargs="?")
    args = parser.parse_args()
    global TOP, DOCS_GIT, PREFIX, DOCS, FUTURE
    root, DOCS, FUTURE = project_root()
    # the paths given are read from where the script runs, before moving to the root
    if args.cmd == "tests":
        args.files = [os.path.relpath(Path(f).resolve(), root) for f in args.files]
    if args.cmd in ("open", "integrate", "render", "render-legacy"):
        if Path(args.feature).is_dir():
            args.feature = os.path.relpath(Path(args.feature).resolve(), root)
        if getattr(args, "out", None):
            args.out = str(Path(args.out).resolve())
    os.chdir(root)
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode == 0:
        TOP = Path(top.stdout.strip()).resolve()
        DOCS_GIT = (root.relative_to(TOP) / DOCS).as_posix()
        rel = root.relative_to(TOP).as_posix()
        PREFIX = "" if rel == "." else rel + "/"
    {"spec": cmd_spec, "tests": cmd_tests, "open": cmd_open, "save": cmd_save,
     "integrate": cmd_integrate, "render": cmd_render,
     "render-legacy": cmd_render_legacy}[args.cmd](args)
    for check, file, line, message in findings:
        print(f"[{check}] {file}:{line}: {message}")
    if findings or args.cmd in ("spec", "tests"):
        print(f"{len(findings)} finding(s)." if findings else "All checks pass.")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
