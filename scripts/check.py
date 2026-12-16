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

  check.py spec [--base <rev>]    [paths] [names] [overlap] [depends]
                                  [model] [definitions] [operations]
                                  [interfaces] [documents] [technical]
                                  [security] [scenarios] [performance]
                                  [migrations] [local-names]
                                  [outline] [not-testable] [open];
                                  [reach] as a notice
  check.py tests [<file or dir>...] [coverage]
  check.py impacted [--base <rev>] [<file or dir>...]   the test files
                                  citing a path of docs/ new or changed
                                  since <rev>, or using one: a
                                  definition by its bold name, a tag by
                                  its path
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
sets which operations count as changed, and for `impacted`, which
paths. `tests` and `impacted` read the comments,
quoted text left out, of the given files, or by default of every
tracked or untracked file outside docs/ and docs_future/ whose path
contains "test".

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

H1 = re.compile(r"^#\s+(.*?)\s*$")
H2 = re.compile(r"^##\s+(.*?)\s*$")
H3 = re.compile(r"^###\s+(.*?)\s*$")   # a group of items inside a section
SUBHEAD = re.compile(r"^###+\s")
# letters of any script; ! = no test; an indented line without a list
# marker continues the line above
TAG = re.compile(r"^(?:\s*(?:[-*]\s+|\d+(?:\.\d+)*\.?\s+))?\[(!?)([^\W_][\w:-]*)\]")
# A numbered item ends its number with a dot: a wrapped line may start with a number, "30 kg."
ITEM = re.compile(r"^\s*(?:[-*]|\d+(?:\.\d+)*\.)\s")
CITE = re.compile(r"(?<![\w/.:~<>%-])/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?(?:/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?)*")
# A citation in a test, in a comment: a quoted path is a string of the code, e.g. a route.
# a path relative to the section its line is under: ./view/title
RELATIVE = re.compile(r"(?<![\w/.:~<>%-])\./[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?(?:/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?)*")
TEST_CITE = re.compile(r"(?<![\w/.:~<>%'\"`-])/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?(?:/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?)*")
EXTENDS = re.compile(r"^Extends\s+(/\S+?)\.?\s*$")
# A case an extension lists: `[unknown] /boards/operations/item-request/unknown applies.`
APPLIES = re.compile(r"^\s*(?:[-*]\s+|\d+(?:\.\d+)*\.?\s+)?\[[^\]]+\]\s+(/\S+?)\s+applies\.?\s*$")
# The labels of an operation of operations.md.
OP_LABEL = re.compile(r"^(Inputs|Definitions|Cases):\s*$")
# A case of an operation: `2. [owner] When the item is not the user's.`
CASE = re.compile(r"^(?:(\d+)\.|[-*])\s+\[(!?[^\W_][\w-]*)\]\s*(.*)$")
# The head of a listed case: `<path> applies.` or `<path> applies, and:`.
LISTED = re.compile(r"^(/\S+?)\s+applies(\.|,\s*and:)\s*$")
COMPOUND = re.compile(r"^\s*[-*]\s+When\s+(?:all|any)\s+of:\s*$")
FREE = re.compile(r"\b(?:Effect|Result):\s*free\.")
# A run, on the Effect: line or as one of its items.
RUNS = re.compile(r"(?:Effect:\s*|^\s*[-*]\s+)runs\s+(/\S+)")
HTML_COMMENT = re.compile(r"<!--.*?-->")
DEPENDS = re.compile(r"^Depends on:\s*(.*)$")
PLAYS = re.compile(r"^Plays:\s*(.*)$")
INLINE_CODE = re.compile(r"`[^`]*`")
# A local name: `<session>`, or in a displayed text, "No task <number>.".
LOCAL_NAME = re.compile(r"<[^\W\d_][\w-]*>")
QUOTES = {'"': '"', "“": "”", "«": "»"}
# A typed name in backticks, a field, an input or a result: `user: /accounts/model/user`.
TYPED = re.compile(r"^[\w-]+:\s+(.+)$")
# A type in backticks alone in model.md: `- A \`/time/model/instant\`.`
WHOLE_PATH = re.compile(r"^/[a-z0-9][a-z0-9-]*(?:/[a-z0-9][a-z0-9-]*)*$")
# The labels of a type section of model.md, in their order.
LABEL = re.compile(r"^(Entity|One of|Invariants|Definitions):\s*$")
LABEL_RANK = {"Entity": 0, "One of": 0, "Invariants": 1, "Definitions": 2}
BOLD = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)
# The documents whose bold names a definition.
DEFINITION_USERS = {"model", "operations", "ui", "api", "outbound", "security", "performance"}
# The shapes of an increment of an outline that changes no specified behavior.
NO_SECTION_SHAPE = re.compile(r"`(?:code-only|tests-only|direct)`")
# A done increment of an outline keeps its number: `<n>. <Name> done`.
DONE = re.compile(r"^\s*\d+\.\s+[^:]*\sdone\.?\s*$")
ENTRY = re.compile(r"^(\d+)\.\s")
PATCH = re.compile(r"^(\d+)\.patch$")
CONFLICT = re.compile(r"^(?:<{7}|>{7})(?:\s|$)")
# The sections of operations.md that are not operations, in English and French.
NOT_OPERATIONS = {"general", "generalites", "initial-state", "etat-initial"}
# The marker of Dev43 4.11 for a statement no test cites, now a `!` tag;
# it may wrap onto the next line.
NOT_TESTABLE = re.compile(r"\(not\s+testable\)", re.IGNORECASE)

findings = []   # (check, file, line, message)
notices = []    # the same, printed without failing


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


def slug(text):
    """Lowercase ASCII: accents removed, spaces to hyphens, rest dropped."""
    text = text.lower().replace("œ", "oe").replace("æ", "ae")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-z0-9 -]", "", text)
    return re.sub(r" +", "-", text.strip())


CONDITIONS = re.compile(r"\b(?:any|all)\s+of:\s*$", re.IGNORECASE)


class Conditions:
    """Follows the items of "any of:" or "all of:": they carry no tag."""
    def __init__(self):
        self.indent = None

    def inside(self, text):
        """Whether text, the next line, is such an item. A blank line
        ends the list."""
        if not text.strip():
            self.indent = None
            return False
        indent = len(text) - len(text.lstrip())
        if self.indent is not None and (indent <= self.indent if ITEM.match(text) else indent == 0):
            self.indent = None
        inside = self.indent is not None and bool(ITEM.match(text))
        if CONDITIONS.search(HTML_COMMENT.sub("", text)):
            self.indent = indent if self.indent is None else self.indent
        return inside


def tag_slug(tag):
    """The path segment of a tag: its `:` stays."""
    return ":".join(slug(part) for part in tag.split(":"))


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


def doc_parts(rel):
    """The domain, document kind and path of a document: a folder of one
    kind of document starts with `_`, and its paths drop the `_`
    (`tasks/_scenarios/checkout.md` is in /tasks, kind scenarios, at
    /tasks/scenarios/checkout)."""
    parts = rel[:-3].split("/")
    k = next((k for k, x in enumerate(parts) if x.startswith("_")), len(parts) - 1)
    domain = "/".join(parts[:k])
    kind = parts[k].lstrip("_").lower()
    base = "/" + "/".join(parts[:k] + [kind] + parts[k + 1:]).lower()
    return domain, kind, base


INTERFACES = {"ui", "api", "outbound"}
# The documents that may be a folder of one file per section.
SECTION_FOLDERS = INTERFACES | {"contents"}


def section_file(rel):
    """In a folder of one file per section, `_ui/`, `_api/`,
    `_outbound/` or `_contents/`: "map" for its README.md, "section"
    for any other file, a section under its # title; None elsewhere."""
    parts = rel.split("/")
    if len(parts) < 2 or parts[-2].lstrip("_") not in SECTION_FOLDERS or not parts[-2].startswith("_"):
        return None
    return "map" if parts[-1].lower() == "readme.md" else "section"


def load_tree(root, label=None):
    """A tree from a folder; its origins start with label instead, if given."""
    if not root.is_dir():
        return {}
    tree = {}
    for p in md_files(root):
        rel = p.relative_to(root).as_posix()
        tree[rel] = read_lines(p, f"{label}/{rel}" if label else None)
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
        self.domains = set()
        self.sections = []   # (domain, document kind, name, slug, origin, section path)
        self.tags = []       # (path, origin, statement, document kind, no test)
        self.cites = []      # (path, origin, file rel)
        self.depends = {}    # domain -> [(path, origin)]
        self.extends = []    # (domain, extended path, own path, origin)
        self.triggers = set()  # paths of the operations with a Trigger line
        self.types = []      # (path, origin): a path used as a type
        self.plays = []      # (scenario path, threat path, origin)
        for rel, lines in tree.items():
            domain, kind, base = doc_parts(rel)
            if domain:
                parts = domain.split("/")
                for i in range(1, len(parts) + 1):
                    self.domains.add("/".join(parts[:i]))
            self.parse(rel, domain, kind, base, lines)
        for d in self.domains:
            self.targets.add("/" + d)

    def parse(self, rel, domain, stem, base, lines):
        part = section_file(rel)
        if part != "map":
            self.targets.add(base)
        section, sec_path, seen, code, span = None, base, {}, False, False
        head = base   # the section or group a tag is under
        parent = None   # in the events of ui.md, the event an outcome is under
        conditions = Conditions()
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
            m = H1.match(text)
            if m and part == "section" and section is None:
                section = m.group(1)
                self.sections.append((domain, stem, section, slug(section), origin, sec_path))
                continue
            m = H2.match(text)
            if m and part == "section" and section is not None:
                # a file of _ui/ is one section: its ## are groups
                head, seen, parent = sec_path + "/" + slug(m.group(1)), {}, None
                self.targets.add(head)
                continue
            if m:
                section, sec_path, seen, parent = m.group(1), base + "/" + slug(m.group(1)), {}, None
                head = sec_path
                self.targets.add(sec_path)
                self.sections.append((domain, stem, section, slug(section), origin, sec_path))
                continue
            m = H3.match(text)
            if m and section:
                head, seen, parent = sec_path + "/" + slug(m.group(1)), {}, None
                self.targets.add(head)
                continue
            if not span:
                self.typed(text, origin, rel, stem)
            plain, span = strip_code(text, span)
            m = DEPENDS.match(text)
            if m and stem == "readme":
                self.depends[domain] = [(c, origin) for c in CITE.findall(INLINE_CODE.sub("", m.group(1)))]
                continue
            m = PLAYS.match(text)
            if m and stem == "scenarios" and section:
                self.plays += [(sec_path, c, origin) for c in CITE.findall(INLINE_CODE.sub("", m.group(1)))]
            m = EXTENDS.match(text)
            if m and stem == "operations" and section:
                self.extends.append((domain, m.group(1), sec_path, origin))
            if text.startswith("Trigger:") and stem == "operations" and section:
                self.triggers.add(sec_path)
            for c in CITE.findall(plain):
                self.cites.append((c, origin, rel))
            for c in RELATIVE.findall(plain):
                self.cites.append((sec_path + c[1:], origin, rel))
            m = TAG.match(text)
            if conditions.inside(text):
                m = None
            if m and m.group(2) == m.group(2).lower() and part != "map":
                tag = tag_slug(m.group(2))
                under = head
                if stem == "ui" and head.endswith("/events"):
                    # an outcome follows its event
                    if text[:1].isspace() and parent:
                        under = head + "/" + parent
                    else:
                        parent = tag
                key = (under, tag)
                if key in seen:
                    report("paths", origin, f"tag [{m.group(2)}] already used in this section, line {seen[key][1]}")
                    continue
                seen[key] = origin
                path = under + "/" + tag
                self.targets.add(path)
                self.tags.append((path, origin, self.statement(lines, i), stem, m.group(1) == "!"))
        self.not_testable(prose)

    def typed(self, text, origin, rel, stem):
        """The paths a line uses as types, in backticks."""
        for m in INLINE_CODE.finditer(text):
            code = m.group(0)[1:-1].strip()
            t = TYPED.match(code)
            found = (CITE.findall(t.group(1)) if t
                     else [code] if stem == "model" and WHOLE_PATH.match(code) else [])
            for c in found:
                self.cites.append((c, origin, rel))
                self.types.append((c, origin))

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


def check_no_future_in_docs():
    needles = {FUTURE.as_posix(), FUTURE.name + "/"}
    for rel, lines in load_tree(DOCS).items():
        for text, origin in lines:
            if any(n in text for n in needles):
                report("paths", origin, f"{DOCS}/ cites {FUTURE}/")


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
        if doc_parts(rel)[1] == "operations":
            d = index.domain_of(path)
            if path.strip("/")[len(d):].strip("/").split("/")[0] in INTERFACES:
                report("depends", origin, f"{path}: an operation never cites an interface")
        if rel == "BACKLOG.md":   # the outline spans the domains
            continue
        own = doc_parts(rel)[0]
        if not own:   # the top level may depend on every domain
            continue
        target = index.domain_of(path)
        if not target:
            report("depends", origin, f"{path}: no domain depends on the top level")
        elif target != own and target not in index.deps(own):
            report("depends", origin, f"{path}: /{own} does not declare /{target}")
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
        ok = (path in index.targets
              and path.startswith(f"/{target}/operations/" if target else "/operations/")
              and (target == domain or target and (not domain or target in index.deps(domain))))
        if not ok:
            report("depends", origin, f"Extends {path}: not an operation of its domain or of a declared one")


def check_reach(index):
    """A notice: the operations no interface runs, no `Effect:` line runs
    and no operation extends. A same-name extension runs with the
    operation it extends."""
    interfaces = ("ui", "api")
    if not any(doc_parts(rel)[1] in interfaces for rel in index.tree):
        return
    ops = {}
    for domain, stem, name, s, origin, _ in index.sections:
        if stem == "operations" and s not in NOT_OPERATIONS:
            ops["/" + (domain + "/" if domain else "") + "operations/" + s] = origin
    run = {c for c, _, rel in index.cites if doc_parts(rel)[1] in interfaces}
    for rel, lines in index.tree.items():
        if doc_parts(rel)[1] == "operations":
            run |= {m.group(1).rstrip(".,") for text, _ in lines for m in RUNS.finditer(text)}
    reached = {p for p in ops if any(c == p or c.startswith(p + "/") for c in run)}
    reached |= {path for _, path, _, _ in index.extends}
    same = {own: path for _, path, own, _ in index.extends
            if own.rsplit("/", 1)[-1] == path.rsplit("/", 1)[-1]}
    while True:
        more = {own for own, path in same.items() if path in reached} - reached
        if not more:
            break
        reached |= more
    for path, origin in ops.items():
        if path not in reached:
            notices.append(("reach", origin[0], origin[1],
                            f"{path} is run by no ui.md or api.md, by no Effect: line, "
                            "and extended by no operation"))


class Operation:
    def __init__(self, domain, name, path, origin):
        self.domain, self.name, self.path, self.origin = domain, name, path, origin
        self.extends = None     # (path, origin)
        self.inputs = []        # names
        self.has_cases = False
        self.cases = []         # Case
        self.earlier = None     # origin of its Earlier: line, in migrations.md
        self.after = []         # (path, origin) of its After: line, in migrations.md
        self.labels = []        # (label, origin)


class Case:
    def __init__(self, number, tag, head, origin):
        self.number, self.tag, self.head, self.origin = number, tag, head, origin
        self.items = []         # lines of its items
        m = LISTED.match(head)
        self.cited = m and m.group(1)
        self.adds = bool(m) and m.group(2) != "."

    @property
    def body(self):
        return " ".join([self.head] + self.items)


def parse_operations(tree, document="operations"):
    """The operations of every operations.md, by path; with document
    "migrations", the migrations of every migrations.md."""
    ops = {}
    for rel, lines in tree.items():
        domain, kind, base = doc_parts(rel)
        if kind != document:
            continue
        op, label, code = None, None, False
        for text, origin in lines:
            if is_fence(text):
                code = not code
                continue
            if code:
                continue
            m = H2.match(text)
            if m:
                op, label = None, None
                if slug(m.group(1)) not in NOT_OPERATIONS:
                    op = Operation(domain, m.group(1), base + "/" + slug(m.group(1)), origin)
                    ops[op.path] = op
                continue
            if op is None or not text.strip():
                continue
            text = HTML_COMMENT.sub("", text).rstrip()   # a mark
            if not text.strip():
                continue
            m = OP_LABEL.match(text)
            if m:
                label = m.group(1)
                op.labels.append((label, origin))
                op.has_cases = op.has_cases or label == "Cases"
                continue
            if label is None and text.startswith("Earlier:"):
                op.earlier = origin
                op.labels.append(("Earlier", origin))
                continue
            if label is None and text.startswith("After:"):
                op.after = [(c, origin) for c in CITE.findall(text)]
                op.labels.append(("After", origin))
                continue
            m = EXTENDS.match(text)
            if m:
                op.extends, label = (m.group(1), origin), None
                continue
            if label == "Inputs":
                m = re.match(r"^[-*]\s+`([\w-]+):", text)
                if m:
                    op.inputs.append(m.group(1))
            elif label == "Cases":
                m = CASE.match(text)
                if m:
                    op.cases.append(Case(m.group(1), m.group(2).lstrip("!"), m.group(3).strip(), origin))
                elif op.cases and text[:1].isspace():
                    case = op.cases[-1]
                    if ITEM.match(text) or case.items:
                        case.items.append(text)
                    else:   # the head wraps onto this line
                        case.head = (case.head + " " + text.strip()).strip()
                        m = LISTED.match(case.head)
                        case.cited, case.adds = m and m.group(1), bool(m) and m.group(2) != "."
    return ops


def check_case_form(op, check="operations"):
    if not op.has_cases:
        report(check, op.origin, f"{op.path} has no Cases:")
        return
    cases = op.cases
    if not cases:
        return
    numbered = [c for c in cases if c.number]
    if len(numbered) not in (0, len(cases)):
        report(check, cases[0].origin, f"{op.path}: the cases are all numbered, or one unnumbered")
        return
    if not numbered:
        if len(cases) > 1:
            report(check, cases[1].origin, f"{op.path}: several cases are numbered")
        elif re.match(r"^(?:When|Otherwise)\b", cases[0].head):
            report(check, cases[0].origin, f"{op.path}: a single case is unnumbered, without a guard")
        return
    for k, case in enumerate(cases):
        last = k == len(cases) - 1
        where = f"{op.path}/{slug(case.tag)}"
        if case.cited:
            if case.adds and not case.items:
                report(check, case.origin, f"{where}: applies, and: is followed by its Effect:")
            continue
        if case.head.startswith("Otherwise"):
            if not last:
                report(check, case.origin, f"{where}: Otherwise is the last case")
        elif last:
            report(check, case.origin, f"{where}: the last case is Otherwise")
        if case.head.startswith(("When ", "Otherwise")):
            end = ":" if case.items else "."
            if not case.head.endswith(end):
                report(check, case.origin,
                       f"{where}: the guard ends with {end!r}, " + ("items follow" if case.items else "no item follows"))
        elif case.head:
            report(check, case.origin, f"{where}: a numbered case starts with its guard")
        elif not case.items or not COMPOUND.match(case.items[0]):
            report(check, case.origin, f"{where}: its first item is - When all of: or - When any of:")


def check_operations(index):
    """The form of the cases of operations.md, and of the extensions."""
    ops = parse_operations(index.tree)
    for op in ops.values():
        check_case_form(op)
    for op in ops.values():
        if not op.extends or op.extends[0] not in ops:
            continue
        base = ops[op.extends[0]]
        same = op.path.rsplit("/", 1)[-1] == base.path.rsplit("/", 1)[-1]
        for name in base.inputs:
            if name not in op.inputs:
                report("operations", op.extends[1], f"{op.path} does not name the inherited input {name}")
        listed = [c for c in op.cases if c.cited]
        own = [c for c in op.cases if not c.cited]
        if listed and own and op.cases.index(listed[-1]) > op.cases.index(own[0]):
            report("operations", own[0].origin, f"{op.path}: the inherited cases come first")
        k = 0
        for inherited in base.cases:
            stating = inherited.cited or f"{base.path}/{slug(inherited.tag)}"
            if k < len(listed) and listed[k].cited == stating:
                if slug(listed[k].tag) != slug(inherited.tag):
                    report("operations", listed[k].origin,
                           f"{op.path}: {stating} keeps its tag [{inherited.tag}]")
                k += 1
            elif FREE.search(inherited.body) and not same:
                continue
            else:
                report("operations", op.extends[1], f"{op.path} does not list {stating}, in order")
        for case in listed[k:]:
            report("operations", case.origin, f"{op.path}: {case.cited} is not the next inherited case")
        tags = {slug(c.tag) for c in base.cases}
        for case in own:
            if slug(case.tag) in tags:
                report("operations", case.origin, f"{op.path}: a new case has a new tag, not [{case.tag}]")
        if op.domain == base.domain:
            for case in listed:
                if case.adds:
                    report("operations", case.origin, f"{op.path}: applies, and: changes only another "
                           f"domain than {base.path} reaches")
        if same:
            for case in own:
                report("operations", case.origin, f"{op.path}: a same-name extension adds no case")
            for name in op.inputs:
                if name not in base.inputs:
                    report("operations", op.extends[1], f"{op.path}: a same-name extension adds no input, "
                           f"not {name}")
            for case in listed:
                if any(re.search(r"\bResult:", t) for t in case.items):
                    report("operations", case.origin, f"{op.path}: a same-name extension adds no result")


def check_migrations(index):
    """The form of migrations.md: next to a model.md; each migration
    After:, then Earlier:, then Cases: in the form of operations.md,
    with no input, no result and no extension; After: cites only
    migrations, with no cycle."""
    for rel in index.tree:
        domain, kind, base = doc_parts(rel)
        if kind == "migrations" and (domain + "/model.md").lstrip("/") not in index.tree:
            report("migrations", (rel, 1), f"{base}: migrations.md is next to a model.md")
    migs = parse_operations(index.tree, "migrations")
    for mig in migs.values():
        check_case_form(mig, "migrations")
        order = [name for name, _ in mig.labels]
        if "Earlier" not in order:
            report("migrations", mig.origin, f"{mig.path} has no Earlier:")
        for name, origin in mig.labels:
            if name in ("Inputs", "Definitions"):
                report("migrations", origin, f"{mig.path}: a migration has no {name}:")
        known = [n for n in order if n in ("After", "Earlier", "Cases")]
        if known != [n for n in ("After", "Earlier", "Cases") if n in known]:
            report("migrations", mig.origin, f"{mig.path}: After:, Earlier:, then Cases:, in this order")
        if mig.extends:
            report("migrations", mig.extends[1], f"{mig.path}: a migration extends nothing")
        for case in mig.cases:
            if any(re.search(r"\bResult:", t) for t in [case.head] + case.items):
                report("migrations", case.origin, f"{mig.path}/{slug(case.tag)}: a migration has no Result:")
        for path, origin in mig.after:
            if path in index.targets and path not in migs:
                report("migrations", origin, f"{path}: After: cites only migrations")
    state = {}

    def visit(path, trail):
        state[path] = 1
        for nxt, origin in migs[path].after:
            if nxt not in migs:
                continue
            if state.get(nxt) == 1:
                cycle = " -> ".join(trail[trail.index(nxt):] + [nxt])
                report("migrations", origin, f"After: cycle: {cycle}")
            elif not state.get(nxt):
                visit(nxt, trail + [nxt])
        state[path] = 2

    for path in sorted(migs):
        if not state.get(path):
            visit(path, [path])


# Interfaces: ui.md and api.md, each a file or a folder

RUN = re.compile(r"\b[Rr]uns\s+(/[a-z0-9][a-z0-9/-]*[a-z0-9])")
ITEM_HEAD = re.compile(r"^(?:[-*]|\d+(?:\.\d+)*\.)\s+")
LEAD_TAG = re.compile(r"^\[!?([^\W_][\w:-]*)\]\s*")
CITED_TAG = re.compile(r"\[!?([^\W_][\w:-]*)\](?!\()")
QUOTED = re.compile(r"\"[^\"]*\"|“[^”]*”")
GIVEN_INPUT = re.compile(r"`([\w-]+):")
ROUTE_VALUE = re.compile(r"<([\w-]+)>")
NAMED_INPUT = re.compile(r"^`([\w-]+)`:")
UI_KIND = re.compile(r"^(?:Page|Dialog|Component)\s+\S")
GENERAL = {"general", "generalites"}


class Section:
    def __init__(self, rel, name, path, origin):
        self.rel, self.name, self.path, self.origin = rel, name, path, origin
        self.lines = []   # (text, origin), outside code, marks removed

    @property
    def general(self):
        return slug(self.name) in GENERAL


class Item:
    """A list item, its wrapped lines joined, or a line of prose (indent
    None). raw is its tag as written, without !."""
    def __init__(self, indent, numbered, raw, text, origin):
        self.indent, self.numbered, self.raw, self.text, self.origin = indent, numbered, raw, text, origin


def interface_sections(tree, kinds=INTERFACES):
    """(domain, kind) -> its sections, for every document of kinds, by
    default ui.md, api.md, outbound.md, and their folders; a file of a
    folder is one section, under its # title."""
    out = {}
    for rel, lines in sorted(tree.items()):
        domain, kind, base = doc_parts(rel)
        part = section_file(rel)
        if kind not in kinds or part == "map":
            continue
        secs = out.setdefault((domain, kind), [])
        sec, code = None, False
        for text, origin in lines:
            if is_fence(text):
                code = not code
                continue
            if code:
                continue
            m = H1.match(text)
            if m and part == "section" and sec is None:
                sec = Section(rel, m.group(1), base, origin)
                secs.append(sec)
                continue
            m = H2.match(text)
            if m and part != "section":
                sec = Section(rel, m.group(1), base + "/" + slug(m.group(1)), origin)
                secs.append(sec)
                continue
            if sec is not None:
                sec.lines.append((HTML_COMMENT.sub("", text).rstrip(), origin))
    return out


UI_LABELS = {"Does:", "Outcomes:"}


def items(lines):
    out, blank, conditions = [], True, Conditions()
    for text, origin in lines:
        if not text.strip():
            conditions.inside(text)
            blank = True
            continue
        if text.strip() in UI_LABELS:
            out.append(Item(None, False, None, text.strip(), origin))
        elif ITEM.match(text):
            body = ITEM_HEAD.sub("", text.strip())
            t = None if conditions.inside(text) else LEAD_TAG.match(body)
            out.append(Item(len(text) - len(text.lstrip()), text.strip()[0].isdigit(),
                            t and t.group(1), body[t.end():] if t else body, origin))
        elif out and out[-1].indent is not None and text[:1].isspace() and not blank:
            out[-1].text += " " + text.strip()
        else:
            out.append(Item(None, False, None, text.strip(), origin))
        blank = False
    return out


def general_of(secs):
    """The tags of `## General`, and the inputs it gives."""
    its = [it for s in secs if s.general for it in items(s.lines)]
    tags = {tag_slug(it.raw) for it in its if it.raw}
    inputs = {slug(m.group(1)) for it in its if it.indent is not None and not it.raw
              and (m := NAMED_INPUT.match(it.text))}
    return tags, inputs


def answers(name, origin, present, ran, general_tags, reserved):
    """The lines of runs: one per case of each operation, unless `## General`
    answers the inherited case; no other tag but the reserved ones.
    present maps a tag to its origin; name(tag) names it in a message."""
    allowed = set(reserved)
    for op in ran:
        allowed |= {slug(c.tag) for c in op.cases}
        for case in op.cases:
            tag = slug(case.tag)
            if case.cited and tag in general_tags:
                if tag in present:
                    report("interfaces", present[tag], f"{name(tag)}: ## General answers this case of {op.path}")
            elif tag not in present:
                report("interfaces", origin, f"{name(tag)} is missing: each case of {op.path} has its line")
    names = ", ".join(op.path for op in ran)
    for tag, at in present.items():
        if tag not in allowed:
            report("interfaces", at, f"{name(tag)} is no case of {names}"
                   + (", no-answer or invalid-<input>" if reserved else ""))


RAISES = re.compile(r"\b[Rr]aises\s+([^\W_][\w-]*)\s+with\s+(.*)$")


def raised(secs):
    """component name -> {event: the values it raises}."""
    out = {}
    for sec in secs:
        if sec.name.startswith("Component "):
            comp = out.setdefault(sec.name[len("Component "):].strip().lower(), {})
            for it in items(sec.lines):
                m = RAISES.search(it.text)
                if m:
                    comp.setdefault(tag_slug(m.group(1)), set()).update(
                        c.rsplit("/", 1)[-1] for c in RELATIVE.findall(m.group(2)))
    return out


GROUP = re.compile(r"^#{2,3}\s+(.*?)\s*$")
UI_GROUPS = ("view", "events")
ON = re.compile(r"^On\s+(.+):$")
BOUND = re.compile(r"`([\w-]+)`\s+from\b")
ELEMENT = re.compile(r"\./view/([a-z0-9][a-z0-9-]*)")
OUTCOME = re.compile(r"^(?:\.|/\S*)/events/[a-z0-9-]+/[a-z0-9-]+$")


def check_ui_section(sec, ops, general_tags, general_inputs, raises):
    its = items(sec.lines)
    if not UI_KIND.match(sec.name):
        report("interfaces", sec.origin, f'section "{sec.name}" is General, Page <name>, Dialog <name> '
               "or Component <name>")
    prose = [it.text for it in its if it.indent is None]
    if sec.name.startswith("Page ") and not (prose and prose[0].startswith("At ")):
        report("interfaces", sec.origin, f"{sec.path}: a page starts with At <route>.")
    groups, current, order = {}, None, []
    for it in its:
        g = GROUP.match(it.text) if it.indent is None else None
        if g:
            current = slug(g.group(1))
            if current not in UI_GROUPS:
                report("interfaces", it.origin, f"{sec.path}: a group is View or Events, not {g.group(1)}")
            order.append(current)
            groups.setdefault(current, [])
        elif current:
            groups[current].append(it)
        elif it.raw:
            report("interfaces", it.origin, f"[{it.raw}]: an element is under View, an event under Events")
    if order != [g for g in UI_GROUPS if g in order]:
        report("interfaces", sec.origin, f"{sec.path}: View comes before Events, each once")
    view, evs = groups.get("view", []), groups.get("events", [])
    elements = {tag_slug(it.raw): it.text for it in view if it.numbered and it.raw}
    dialogs = {t for t, text in elements.items() if text.startswith("Dialog ")}
    sources = set(elements)
    for text in prose:
        if text.startswith("Given "):
            sources |= {slug(n) for n in GIVEN_INPUT.findall(text)}
        if text.startswith("At "):
            sources |= {slug(n) for n in ROUTE_VALUE.findall(text)}
    holding = {}       # element -> the component it holds
    for t, text in elements.items():
        if text.startswith("Component "):
            name = text[len("Component "):].lower()
            known = [c for c in raises if name.startswith(c)]
            if known:
                holding[t] = max(known, key=len)
    tops = [i for i, it in enumerate(evs) if it.indent == 0]
    for n, i in enumerate(tops):
        end = tops[n + 1] if n + 1 < len(tops) else len(evs)
        check_ui_event(sec, evs[i], evs[i + 1:end], ops, general_tags,
                       sources | general_inputs, elements, dialogs, holding, raises,
                       "Kept across pages." in prose)
    for it in its:
        text = QUOTED.sub("", INLINE_CODE.sub("", it.text))
        for raw in CITED_TAG.findall(text):
            report("interfaces", it.origin, f"[{raw}]: brackets only define a tag; cite it by its path")


def check_ui_event(sec, it, body, ops, general_tags, sources, elements, dialogs, holding, raises,
                   kept=False):
    """An event: On <trigger>: or On any of:, then Does:; what it does;
    the outcomes of its run after Outcomes:."""
    if not it.raw:
        report("interfaces", it.origin, f"{sec.path}: an event is tagged")
        return
    name = f"{sec.path}/events/{tag_slug(it.raw)}"
    m = ON.match(it.text)
    if not m:
        report("interfaces", it.origin, f"{name}: an event says On <trigger>: or On any of:")
        return
    labels = {b.text: k for k, b in enumerate(body) if b.indent is None and b.text in UI_LABELS}
    if m.group(1) == "any of":
        if "Does:" not in labels:
            report("interfaces", it.origin, f"{name}: Does: follows the items of On any of:")
            return
        triggers = [b.text for b in body[:labels["Does:"]] if b.indent is not None]
        start = labels["Does:"] + 1
    else:
        if "Does:" in labels:
            report("interfaces", body[labels["Does:"]].origin, f"{name}: Does: follows only On any of:")
        triggers, start = [m.group(1)], 0
    stop = labels.get("Outcomes:", len(body))
    does = [b for b in body[start:stop] if b.indent is not None]
    outs = [b for b in body[stop + 1:] if b.indent is not None]
    listed = set()
    for t in (t.rstrip(";.").strip() for t in triggers):
        if t == "arrival" or t.startswith("every ") or OUTCOME.match(t):
            continue
        if t == "change of page":
            if not kept:
                report("interfaces", it.origin, f"{name}: change of page is a trigger of a component "
                       "kept across pages")
            continue
        e = ELEMENT.search(t)
        if not e:
            report("interfaces", it.origin, f'{name}: trigger "{t}" is arrival, every <duration>, '
                   "an action on ./view/<element>, or an outcome")
            continue
        el = e.group(1)
        if el not in elements:
            report("interfaces", it.origin, f"{name}: ./view/{el} is no element of {sec.path}")
        elif t.startswith("close of ") and el not in dialogs:
            report("interfaces", it.origin, f"{name}: ./view/{el} is no dialog of {sec.path}")
        if " from " in t:
            listed |= raises.get(holding.get(el), {}).get(tag_slug(t.split()[0]), set())
    run = None
    for b in does:
        r = RUN.search(b.text)
        if r:
            run = r.group(1)
            listed |= {slug(x) for x in BOUND.findall(b.text)}
    present, level = {}, None
    for b in outs:
        level = b.indent if level is None else level
        if b.indent == level and b.raw:
            present[tag_slug(b.raw)] = b.origin
        elif b.indent > level and RUN.search(b.text):
            report("interfaces", b.origin, f"{name}: an outcome runs no operation: a follow-up does")
    if "Outcomes:" in labels and not run:
        report("interfaces", body[stop].origin, f"{name}: Outcomes: follow an event that runs an operation")
    if run not in ops:
        return
    op = ops[run]
    reserved = {"no-answer"} | {"invalid-" + slug(n) for n in op.inputs}
    answers(lambda tag: f"{name}/{tag}", it.origin, present, [op], general_tags, reserved)
    for n in op.inputs:
        if slug(n) not in sources | listed:
            report("interfaces", it.origin, f"{name}: input {n} of {run} has no source: an element, "
                   "a given value, a value of the route, a raised value, ## General or with")


def check_api_section(sec, ops, general_tags):
    its = items(sec.lines)
    binding = []
    for it in its:
        if it.indent is not None:
            break
        binding.append(it)
    text = " ".join(it.text for it in binding)
    origin = binding[0].origin if binding else sec.origin
    m = RUN.search(text)
    if not m:
        report("interfaces", origin, f"{sec.path}: a call starts with its binding, then runs <operation>.")
        return
    if m.group(1) not in ops:
        return
    present = {}
    for it in its[len(binding):]:
        if it.indent == 0 and it.raw:
            present[tag_slug(it.raw)] = it.origin
    answers(lambda tag: f"{sec.path}/{tag}", origin, present, [ops[m.group(1)]], general_tags, set())


AFTER = re.compile(r"^After\b")
PATH = re.compile(r"(?<![\w/.`])(/[a-z0-9][a-z0-9/-]*[a-z0-9])")


def api_answers(all_secs):
    """The path of each call of api.md -> the tags of its lines."""
    out = {}
    for (domain, kind), secs in all_secs.items():
        if kind != "api":
            continue
        for sec in secs:
            if not sec.general:
                out[sec.path] = {tag_slug(it.raw): it.origin for it in items(sec.lines)
                                 if it.indent == 0 and it.raw}
    return out


def check_outbound_section(sec, ops, calls):
    """A send follows cases of operations; no call runs an operation; a
    callee with its own specification has a line per answer of its call."""
    its = items(sec.lines)
    for it in its:
        if RUN.search(it.text):
            report("interfaces", it.origin, f"{sec.path}: outbound.md runs no operation: an answer "
                   "that changes the state triggers a call by the system in api.md")
    if its and its[0].indent is None and AFTER.match(its[0].text):
        cited = PATH.findall(its[0].text)
        if not cited:   # After any of:, its cases as items
            cited = [p for it in its[1:] if it.indent is not None and not it.raw
                     for p in PATH.findall(it.text)[:1]]
        for path in cited:
            op, _, tag = path.rpartition("/")
            if op not in ops or tag not in {slug(c.tag) for c in ops[op].cases}:
                report("interfaces", its[0].origin, f"{sec.path}: After cites {path}, no case of an operation")
    present = {tag_slug(it.raw): it.origin for it in its if it.indent == 0 and it.raw}
    request = next((it for it in its if it.indent == 0 and it.raw and tag_slug(it.raw) == "request"), None)
    m = request and re.match(r"^(/[a-z0-9][a-z0-9/-]*[a-z0-9])", request.text)
    if not m or m.group(1) not in calls:
        return
    callee = m.group(1)
    for tag in calls[callee]:
        if tag not in present:
            report("interfaces", request.origin, f"{sec.path}/{tag} is missing: each answer of {callee} has its line")
    for tag, at in present.items():
        if tag not in calls[callee] and tag not in ("request", "failed"):
            report("interfaces", at, f"{sec.path}/{tag} is no answer of {callee}, request or failed")


def check_interfaces(index):
    """The sections of ui.md, api.md and outbound.md, and the lines
    answering each case of the operations they run."""
    ops = parse_operations(index.tree)
    all_secs = interface_sections(index.tree)
    calls = api_answers(all_secs)
    for (domain, kind), secs in all_secs.items():
        general_tags, general_inputs = general_of(secs)
        raises = raised(secs) if kind == "ui" else {}
        seen = set()
        for sec in secs:
            if sec.general and sec.rel in seen and not section_file(sec.rel):
                report("interfaces", sec.origin, "## General is the first section")
            seen.add(sec.rel)
            if sec.general:
                continue
            if kind == "ui":
                check_ui_section(sec, ops, general_tags, general_inputs, raises)
            elif kind == "api":
                check_api_section(sec, ops, general_tags)
            else:
                check_outbound_section(sec, ops, calls)
    same = {own: path for _, path, own, _ in index.extends
            if own.rsplit("/", 1)[-1] == path.rsplit("/", 1)[-1]}
    for c, origin, rel in index.cites:
        if doc_parts(rel)[1] not in INTERFACES:
            continue
        for own, path in same.items():
            if c == own or c.startswith(own + "/"):
                report("interfaces", origin, f"{c}: a same-name extension runs by the path "
                       f"it extends, {path}{c[len(own):]}")


# The sections of technical.md, in their order, and the groups of its Tests.
TECH_SECTIONS = ["stack", "architecture", "conventions", "tests"]
TECH_GROUPS = ["levels", "budget", "rules", "checks"]
# The line saying where the operations of its level run.
RUN_ON = re.compile(r"^\s*[-*]\s+The operations run\b")
# The line saying where one operation runs, in place of that of its level.
OP_RUN_ON = re.compile(r"^\s*[-*]\s+`?(/[^\s`]+)`?\s+runs on\b")
FULL_CHECK = re.compile(r"^\s*[-*]\s+Full:")


def check_contents(index):
    """The sections of contents.md: `## General` first, then each text,
    starting with its Goal:, untagged, cited by another document."""
    cited = {c for c, _, rel in index.cites if doc_parts(rel)[1] != "contents"}
    for (domain, kind), secs in interface_sections(index.tree, {"contents"}).items():
        seen = set()
        for sec in secs:
            if sec.general and sec.rel in seen and not section_file(sec.rel):
                report("contents", sec.origin, "## General is the first section")
            seen.add(sec.rel)
            for text, origin in sec.lines:
                m = TAG.match(text)
                if m:
                    report("contents", origin, f"[{m.group(2)}]: contents.md has no tags")
            if sec.general:
                continue
            first = next((t for t, _ in sec.lines if t.strip()), "")
            if not first.startswith("Goal:"):
                report("contents", sec.origin, f"{sec.path}: a text starts with Goal:")
            if sec.path not in cited:
                report("contents", sec.origin, f"{sec.path}: no document cites this text")


def check_scenarios(index):
    """Each scenario: `Plays:` first, in an abuse scenario only, then the
    starting state, then its steps, a numbered list; no tags. Each path
    of a `Plays:` line is a threat, tagged without `!`."""
    for rel, lines in sorted(index.tree.items()):
        if doc_parts(rel)[1] != "scenarios":
            continue
        section, first, code, bulleted = None, False, False, False
        for text, origin in lines:
            if is_fence(text):
                code = not code
                continue
            if code:
                continue
            m = H2.match(text)
            if m:
                section, first, bulleted = m.group(1), True, False
                continue
            if section is None or not text.strip():
                continue
            if PLAYS.match(text) and not first:
                report("scenarios", origin, f"{section}: Plays: is the first line of a scenario")
            first = False
            m = TAG.match(text)
            if m:
                report("scenarios", origin, f"[{m.group(2)}]: a scenario has no tags")
            elif re.match(r"^[-*]\s", text) and not bulleted:
                bulleted = True
                report("scenarios", origin, f"{section}: the steps are a numbered list")
    threats = {path: untested for path, _, _, stem, untested in index.tags if stem == "security"}
    for scenario, path, origin in index.plays:
        if path not in index.targets:
            continue
        if path not in threats:
            report("scenarios", origin, f"{path}: Plays: cites a threat")
        elif threats[path]:
            report("scenarios", origin, f"{path}: a threat a scenario plays has a test; drop the ! of its tag")


def check_file_or_folder(root):
    """A document is a file or a folder of its kind, never both:
    `design.md` or `_design/`."""
    if not root.is_dir():
        return
    for d in sorted(p for p in root.rglob("_*") if p.is_dir()):
        if "_design" in d.relative_to(root).parts[:-1]:
            continue
        twin = d.with_name(d.name[1:] + ".md")
        if twin.is_file():
            report("documents", (twin.as_posix(), 0),
                   f"{twin.name} and {d.name}/: a file or a folder, never both")


def check_documents(index):
    """The documents the top level always has."""
    if not index.tree:
        return
    for name in ("technical.md", "security.md"):
        if name not in index.tree:
            report("documents", (DOCS.as_posix(), 0), f"no {name} at the top level")


def check_technical(index):
    """The sections of each technical.md; each operation under exactly
    one line saying where it runs: the line naming it, or that of its
    domain or of the top level."""
    run_on = {}   # domain ("" at the top level) -> origin of its line
    op_run_on = {}   # operation path -> (domain of its technical.md, origin)
    for rel, lines in sorted(index.tree.items()):
        domain, kind, base = doc_parts(rel)
        if kind != "technical":
            continue
        sections, groups, section, code, full = [], [], None, False, False
        for text, origin in lines:
            if is_fence(text):
                code = not code
                continue
            if code:
                continue
            m = H2.match(text)
            if m:
                section = slug(m.group(1))
                if section not in TECH_SECTIONS:
                    report("technical", origin, f'section "{m.group(1)}" is Stack, Architecture, '
                           "Conventions or Tests")
                sections.append((section, origin))
                continue
            m = H3.match(text)
            if m:
                group = slug(m.group(1))
                if section != "tests" or group not in TECH_GROUPS:
                    report("technical", origin, f'group "{m.group(1)}": the groups are Levels, Budget, '
                           "Rules and Checks, under Tests")
                groups.append((group, origin))
                continue
            m = TAG.match(text)
            if m and not m.group(1):
                report("technical", origin, f"[{m.group(2)}]: a tag of technical.md starts with !")
            if RUN_ON.match(text):
                if domain in run_on:
                    report("technical", origin, f"{base}: the operations run on one line, "
                           f"line {run_on[domain][1]}")
                else:
                    run_on[domain] = origin
            m = OP_RUN_ON.match(text)
            if m:
                path = m.group(1)
                if path in op_run_on:
                    report("technical", origin, f"{path}: where it runs is on one line, "
                           f"{op_run_on[path][1][0]} line {op_run_on[path][1][1]}")
                else:
                    op_run_on[path] = (domain, origin)
            if section == "tests" and groups and groups[-1][0] == "checks" and FULL_CHECK.match(text):
                full = True
        for order, what in ((sections, TECH_SECTIONS), (groups, TECH_GROUPS)):
            names = [n for n, _ in order if n in what]
            if names != [n for n in what if n in names]:
                report("technical", order[0][1], f"{base}: {', '.join(n.capitalize() for n in what)}, "
                       "in this order, each once")
        if not domain:
            origin = (lines[0][1] if lines else (rel, 0))
            names = {n for n, _ in sections}
            for need in ("stack", "tests"):
                if need not in names:
                    report("technical", origin, f"{base} has no ## {need.capitalize()}")
            if "tests" in names:
                have = {n for n, _ in groups}
                for need in ("levels", "budget", "checks"):
                    if need not in have:
                        report("technical", origin, f"{base}: ## Tests has no ### {need.capitalize()}")
                if "checks" in have and not full:
                    report("technical", origin, f"{base}: ### Checks has no Full: line")
    ops = parse_operations(index.tree)
    for path, (domain, origin) in sorted(op_run_on.items()):
        if path not in ops:
            report("technical", origin, f"{path}: no such operation")
        elif domain and domain != ops[path].domain:
            report("technical", origin, f"{path}: named in the technical.md of /{domain}, "
                   "not of its own domain or the top level")
    for path, op in sorted(ops.items()):
        if path in op_run_on:
            continue
        lines = [d for d in ("", op.domain) if d in run_on]
        if not lines:
            report("technical", op.origin, f"{path}: no technical.md says where it runs")
        elif len(lines) > 1 and op.domain:
            report("technical", run_on[op.domain],
                   f"/{op.domain}: the top-level technical.md already says where its operations run")


# The sections of security.md, in their order.
SEC_SECTIONS = ["assets", "actors", "boundaries", "threats"]
# A boundary of `## Boundaries`, its name first: `- Share link: the shared schedule, …`
BOUNDARY = re.compile(r"^[-*]\s+([^:]+?):")
# A nested path item of a ruling: `    - /accounts/operations/general/member`
PATH_ITEM = re.compile(r"^\s+[-*]\s+(/\S+?)\.?\s*$")


def check_security(index):
    """The sections of each security.md; a threat under a group of
    `## Threats` naming a boundary of its security.md or of a domain it
    depends on, any at the top level; the nested paths of a ruling cite
    statements, never a threat."""
    boundaries = {}   # domain -> slugs of its boundaries
    groups = []       # (domain, slug, name, origin, base)
    for rel, lines in sorted(index.tree.items()):
        domain, kind, base = doc_parts(rel)
        if kind != "security":
            continue
        own = boundaries.setdefault(domain, set())
        sections, section, group, code = [], None, None, False
        for text, origin in lines:
            if is_fence(text):
                code = not code
                continue
            if code:
                continue
            m = H2.match(text)
            if m:
                section, group = slug(m.group(1)), None
                if section not in SEC_SECTIONS:
                    report("security", origin, f'section "{m.group(1)}" is Assets, Actors, '
                           "Boundaries or Threats")
                sections.append((section, origin))
                continue
            m = H3.match(text)
            if m:
                if section != "threats":
                    report("security", origin, f'group "{m.group(1)}": groups are under ## Threats')
                else:
                    group = slug(m.group(1))
                    groups.append((domain, group, m.group(1), origin, base))
                continue
            m = BOUNDARY.match(text)
            if m and section == "boundaries":
                own.add(slug(m.group(1)))
            m = TAG.match(text)
            if m and (section != "threats" or group is None):
                report("security", origin, f"[{m.group(2)}]: a threat is under a ### group of ## Threats")
            m = PATH_ITEM.match(text)
            if m and section == "threats":
                d = index.domain_of(m.group(1))
                if m.group(1).strip("/")[len(d):].strip("/").split("/")[0] == "security":
                    report("security", origin, f"{m.group(1)}: a ruling cites statements, never a threat")
        names = [n for n, _ in sections if n in SEC_SECTIONS]
        if names != [n for n in SEC_SECTIONS if n in names]:
            report("security", sections[0][1], f"{base}: Assets, Actors, Boundaries, Threats, "
                   "in this order, each once")
    for domain, group, name, origin, base in groups:
        if domain:
            known = boundaries.get(domain, set()).union(*(boundaries.get(d, set()) for d in index.deps(domain)))
        else:
            known = set().union(*boundaries.values())
        if group not in known:
            report("security", origin, f'### {name}: no boundary of {base} or of a domain it depends on')


# The sections of performance.md, in their order.
PERF_SECTIONS = ["sizes", "response-times"]
# A limit of `## Response times`, an item of the list, not nested.
TOP_ITEM = re.compile(r"^(?:[-*]|\d+\.)\s")


def check_performance(index):
    """performance.md at the top level only; its sections; sizes
    untagged; each limit of `## Response times` tagged."""
    for rel, lines in sorted(index.tree.items()):
        domain, kind, base = doc_parts(rel)
        if kind != "performance":
            continue
        origin = lines[0][1] if lines else (rel, 0)
        if domain:
            report("performance", origin, f"{base}: performance.md is at the top level only")
        sections, section, code = [], None, False
        for text, origin in lines:
            if is_fence(text):
                code = not code
                continue
            if code:
                continue
            m = H2.match(text)
            if m:
                section = slug(m.group(1))
                if section not in PERF_SECTIONS:
                    report("performance", origin, f'section "{m.group(1)}" is Sizes or Response times')
                sections.append((section, origin))
                continue
            m = H3.match(text)
            if m:
                report("performance", origin, f'group "{m.group(1)}": performance.md has no groups')
                continue
            m = TAG.match(text)
            if m and section != "response-times":
                report("performance", origin, f"[{m.group(2)}]: only a limit of ## Response times "
                       "is tagged")
            elif not m and section == "response-times" and TOP_ITEM.match(text):
                report("performance", origin, "a limit of ## Response times is tagged")
        names = [n for n, _ in sections if n in PERF_SECTIONS]
        if sections and names != [n for n in PERF_SECTIONS if n in names]:
            report("performance", sections[0][1], f"{base}: Sizes, Response times, in this order, "
                   "each once")


def check_model(index):
    """The form of model.md: each type section in its shape, tags in its
    Invariants: and Definitions: lists, entities held in the state, the
    first section, named after the domain, or State at the top level; types are sections of a
    model.md."""
    for path, origin in index.types:
        if not re.search(r"(?:^|/)model/[a-z0-9-]+$", path):
            report("model", origin, f"{path} is used as a type, but is no section of a model.md")
    for rel, lines in index.tree.items():
        domain, kind, base = doc_parts(rel)
        if kind != "model":
            continue
        sections, code = [], False   # [name, origin, lines, labels, entity]
        for text, origin in lines:
            if is_fence(text):
                code = not code
                continue
            if code:
                continue
            m = H2.match(text)
            if m:
                sections.append([m.group(1), origin, [], [], False])
                continue
            if not sections:
                continue
            name, _, body, labels, _ = sec = sections[-1]
            body.append(text)
            m = LABEL.match(text)
            if m:
                label = m.group(1)
                if labels and LABEL_RANK[label] <= LABEL_RANK[labels[-1]]:
                    report("model", origin, f"{label}: out of place in {name}: Entity: or One of:, "
                           "then Invariants:, then Definitions:, each once")
                labels.append(label)
                sec[4] = sec[4] or label == "Entity"
                continue
            current = labels[-1] if labels else None
            t = TAG.match(text)
            if t and current not in ("Invariants", "Definitions"):
                report("model", origin, f"tag [{t.group(2)}] outside the Invariants: and Definitions: lists")
        entities = [s for s in sections[1:] if s[4]]
        if not entities and not (sections and sections[0][4]):
            continue
        state = sections[0]
        if domain and slug(state[0]) != slug(domain.split("/")[-1]):
            report("model", state[1], f"the first section, the state, is named after the domain /{domain}")
        elif not domain and slug(state[0]) != "state":
            report("model", state[1], "the first section, the state, is named State at the top level")
        held = "\n".join(state[2])
        for name, origin, *_ in entities:
            path = base + "/" + slug(name)
            if not re.search(re.escape(path) + r"(?![\w-])", held):
                report("model", origin, f"entity {path} is held in no field of the state "
                       f"{base}/{slug(state[0])}")


def bold_name(text):
    return " ".join(text.lower().split())


def name_forms(name):
    """A bold name, and its singular when it ends in s or es."""
    return {name, name[:-1] if name.endswith("s") else name, name[:-2] if name.endswith("es") else name}


def check_definitions(index):
    """A name in bold names a definition of its domain or of a domain it
    depends on; at the top level, of any domain."""
    defined, uses = {}, []   # domain -> names; (domain, name, origin)
    for rel, lines in index.tree.items():
        domain, kind, _ = doc_parts(rel)
        if kind not in DEFINITION_USERS:
            continue
        prose, code, span, label = [], False, False, None
        for i, (text, origin) in enumerate(lines):
            if is_fence(text):
                code, span = not code, False
                continue
            if code:
                continue
            if not text.strip() or text.startswith("#"):
                span = False
            if text.startswith("#") or LABEL.match(text):
                label = LABEL.match(text) and LABEL.match(text).group(1)
            plain, span = strip_code(text, span)
            prose.append((plain, origin))
            if label == "Definitions" and TAG.match(text):
                stmt = strip_code(Index.statement(lines, i), False)[0]
                head = stmt.split(":", 1)[0]
                for m in BOLD.finditer(head):
                    defined.setdefault(domain, set()).add(bold_name(m.group(1)))
        joined = "\n".join(t for t, _ in prose)
        for m in BOLD.finditer(joined):
            uses.append((domain, bold_name(m.group(1)), prose[joined.count("\n", 0, m.start())][1]))
    for domain, name, origin in uses:
        scope = (set().union(*defined.values()) if not domain else
                 set().union(*(defined.get(d, set()) for d in [domain, *index.deps(domain)])))
        if not name_forms(name) & scope:
            where = f"/{domain} or a domain it depends on" if domain else "any domain"
            report("definitions", origin, f"**{name}** names no definition of {where}")


def unquoted(text, close):
    """Text outside the quotes of a displayed text, and the closing mark
    of a quote still open at its end, or None: a quote may wrap onto the
    next line."""
    out = []
    for c in text:
        if close:
            close = None if c == close else close
        elif c in QUOTES:
            close = QUOTES[c]
        else:
            out.append(c)
    return "".join(out), close


def check_local_names(index):
    """A local name stands in backticks or in the quotes of a displayed
    text."""
    for rel, lines in index.tree.items():
        code, span, close = False, False, None
        for text, origin in lines:
            if is_fence(text):
                code, span, close = not code, False, None
                continue
            if code:
                continue
            if not text.strip() or text.startswith("#"):
                span, close = False, None
                continue
            plain, span = strip_code(HTML_COMMENT.sub("", text), span)
            plain, close = unquoted(plain, close)
            for m in LOCAL_NAME.finditer(plain):
                report("local-names", origin,
                       f"{m.group(0)} stands in backticks or in the quotes of a displayed text")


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
        if rel.split("/")[-1] != "operations.md":
            continue
        domain = "/".join(rel.split("/")[:-1])
        base = "/" + (domain + "/" if domain else "") + "operations"
        name, body = None, []
        for text, _ in lines + [("## ", None)]:
            m = H2.match(text) if text != "## " else True
            if m:
                if name:
                    out[base + "/" + slug(name)] = (domain, "\n".join(body).strip())
                name, body = (m.group(1) if m is not True else None), []
            elif name:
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
        check_depends(index)
        check_model(index)
        check_definitions(index)
        check_operations(index)
        check_interfaces(index)
        check_contents(index)
        check_scenarios(index)
        check_documents(index)
        check_technical(index)
        check_security(index)
        check_performance(index)
        check_migrations(index)
        check_local_names(index)
    found = capture(run)
    return held["index"], found


def cmd_spec(args):
    docs = load_tree(DOCS)
    index, found = spec_checks(docs)
    findings.extend(found)
    check_no_future_in_docs()
    check_file_or_folder(DOCS)
    check_reach(index)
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


COMMENT = re.compile(r"#|//|/\*|<!--|^\s*\*")


def comments(lines):
    """The comment of each line, "" for none: after `#` or `//`, or
    inside `/* */` or `<!-- -->`. Tests cite paths in a comment."""
    block = False
    for text in lines:
        if block:
            end = re.search(r"\*/|-->", text)
            block = not end
            yield text[:end.start()] if end else text
            continue
        m = COMMENT.search(text)
        if not m:
            yield ""
            continue
        rest = text[m.end():]
        if m.group(0) in ("/*", "<!--"):
            end = re.search(r"\*/|-->", rest)
            block = not end
            rest = rest[:end.start()] if end else rest
        yield rest


def cmd_tests(args):
    index = Index(load_tree(DOCS))
    known = set(index.domains) | {t.strip("/").split("/")[0] for t in index.targets}
    cited = set()
    for f in expand(args.files) if args.files else default_test_files():
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for n, text in enumerate(comments(lines), 1):
            for c in TEST_CITE.findall(QUOTED.sub("", text)):
                if c.strip("/").split("/")[0] not in known:
                    continue
                if c in index.targets:
                    cited.add(c)
                else:
                    report("coverage", (f.as_posix(), n), f"{c} does not resolve")
    # a threat a scenario plays is covered by the test of that scenario
    cited |= {path for scenario, path, _ in index.plays if scenario in cited}
    # a rule of `## General` applied by cases is covered by their tests
    applied = {m.group(1) for _, _, stmt, _, _ in index.tags if (m := APPLIES.match(stmt))}
    for path, origin, stmt, stem, untested in index.tags:
        if untested and path in cited:
            report("coverage", origin, f"{path} has a test; drop the ! of its tag")
        elif path not in cited | applied and not untested:
            report("coverage", origin, f"{path} has no test")
    for domain, stem, name, s, origin, path in index.sections:
        if stem == "scenarios" and path not in cited:
            report("coverage", origin, f"scenario {path} has no test")


# impacted

def indent_of(text):
    return len(text) - len(text.lstrip())


def blocks(tree):
    """The text of each tag and section of a tree, by path: a tag, its
    line and the lines below it, more indented; a section, its heading
    and its lines up to the next section."""
    index = []
    capture(lambda: index.append(Index(tree)))   # its findings are those of spec
    index = index[0]
    where = {origin: (rel, i) for rel, lines in tree.items() for i, (_, origin) in enumerate(lines)}
    out = {}
    for path, origin, _, _, _ in index.tags:
        rel, i = where[origin]
        lines = [t for t, _ in tree[rel]]
        base, body = indent_of(lines[i]), [lines[i].strip()]
        for text in lines[i + 1:]:
            if not text.strip():
                continue
            if text.startswith("#") or indent_of(text) <= base:
                break
            body.append(text.strip())
        out[path] = "\n".join(body)
    for _, _, _, _, origin, path in index.sections:
        rel, i = where[origin]
        level = len(tree[rel][i][0]) - len(tree[rel][i][0].lstrip("#"))
        body = [tree[rel][i][0]]
        for text, _ in tree[rel][i + 1:]:
            m = re.match(r"^(#+)\s", text)
            if m and len(m.group(1)) <= level:
                break
            body.append(text.rstrip())
        out[path] = "\n".join(body).strip()
    return index, out


def changed_paths(before, after):
    """The paths of after whose text is new or changed since before, and
    those whose text uses one of them: a definition by its bold name, a
    tag by its path."""
    index, now = blocks(after)
    _, then = blocks(before)
    changed = {p for p, text in now.items() if then.get(p) != text}
    path_of = {origin: path for path, origin, *_ in index.tags}
    names = {}   # bold name of a definition -> its path
    for rel, lines in after.items():
        label, code = None, False
        for text, origin in lines:
            if is_fence(text):
                code = not code
            if code or is_fence(text):
                continue
            if text.startswith("#") or LABEL.match(text) or OP_LABEL.match(text):
                m = LABEL.match(text) or OP_LABEL.match(text)
                label = m and m.group(1)
            if label == "Definitions" and origin in path_of:
                head = now[path_of[origin]].split(":", 1)[0]
                for m in BOLD.finditer(head):
                    names[bold_name(m.group(1))] = path_of[origin]
    tags = set(path_of.values())
    while True:
        used = {n for n, p in names.items() if p in changed}
        more = set()
        for path, text in now.items():
            if path in changed or path not in tags:
                continue
            bold = {f for m in BOLD.finditer(text) for f in name_forms(bold_name(m.group(1)))}
            cited = set(CITE.findall(text))
            if bold & used or cited & changed & tags:
                more.add(path)
        if not more:
            return changed
        changed |= more


def cmd_impacted(args):
    changed = changed_paths(tree_from_git(args.base), load_tree(DOCS))
    out = set()
    for f in expand(args.files) if args.files else default_test_files():
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for text in comments(lines):
            if set(TEST_CITE.findall(QUOTED.sub("", text))) & changed:
                out.add(f.as_posix())
                break
    for f in sorted(out):
        print(f)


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
    impacted = sub.add_parser("impacted")
    impacted.add_argument("--base", default="HEAD")
    impacted.add_argument("files", nargs="*")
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
    if args.cmd in ("tests", "impacted"):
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
    {"spec": cmd_spec, "tests": cmd_tests, "impacted": cmd_impacted, "open": cmd_open, "save": cmd_save,
     "integrate": cmd_integrate, "render": cmd_render,
     "render-legacy": cmd_render_legacy}[args.cmd](args)
    for check, file, line, message in notices:
        print(f"Notice [{check}] {file}:{line}: {message}")
    for check, file, line, message in findings:
        print(f"[{check}] {file}:{line}: {message}")
    if findings or args.cmd in ("spec", "tests"):
        print(f"{len(findings)} finding(s)." if findings else "All checks pass.")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
