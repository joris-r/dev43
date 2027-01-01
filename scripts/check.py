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

  check.py spec [--base <rev>]    [paths] [form] [names] [overlap] [depends]
                                  [model] [definitions] [operations]
                                  [interfaces] [contents] [documents]
                                  [technical] [security] [scenarios]
                                  [performance] [migrations] [protocols]
                                  [local-names]
                                  [outline] [not-testable] [open];
                                  [reach] as a notice
  check.py tests [<file or dir>...] [coverage]
  check.py impacted [--base <rev>] [<file or dir>...]   the test files
                                  citing a path of docs/ new or changed
                                  since <rev>, or using one: a
                                  definition by a call, a tag by its
                                  path
  check.py open <feature> [<n>]   docs/ with the patches of the feature
                                  before n applied and staged, and
                                  n.patch on top, not staged; refused if
                                  docs/ has staged changes, conflict
                                  markers or .rej files, or ignored files
                                  that the patches would overwrite
  check.py save                   n.patch from the edits, docs/ restored,
                                  the later patches rebased, those left
                                  empty removed
  check.py close                  docs/ restored, the edits discarded,
                                  the patches as they were; save and
                                  close unstage docs/; the way out when
                                  open, save or close stopped halfway
  check.py integrate <feature>    applies the feature's first patch to
                                  docs/ and deletes it
  check.py render <feature> [<out dir>] [--to <n>]   docs/ with the
                                  feature applied, up to n.patch, in a
                                  new temporary folder by default
  check.py recite <feature> [--write] [<file or dir>...]   the citations
                                  of the tests against the feature's
                                  paths.txt, one line per path that
                                  moves: `<old> -> <new>`, `<old> ->
                                  <new>, <new>`, `<old> -> none`, or
                                  `<old>/* -> <new>/*`; reports the
                                  paths that move without a line;
                                  with --write, once the patches are
                                  integrated, rewrites the citations
                                  with one new path and lists the others

A feature is docs_future/<feature>/: its BACKLOG.md, and <n>.patch for
each increment n of its outline that changes docs/, each applying to
docs/ with the patches before it.

`--base` is the last commit before the increment (default: HEAD); it
sets which operations count as changed, for `impacted`, which paths,
and where the paths under `## Changes of behavior` of a feature may
also resolve. `tests`, `impacted` and `recite` read the comments,
quoted text left out, of the given files, or by default of every
tracked or untracked file outside docs/ and docs_future/ whose path
contains "test". In a .py file, a `#` in a string starts no comment.

Prints one line per finding and exits 1 if there is any.
"""
import argparse
import functools
import hashlib
import io
import json
import os
import posixpath
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tokenize
import unicodedata
from pathlib import Path

DOCS = Path("docs")            # the specification, from the project root
FUTURE = Path("docs_future")   # the future features, from the project root
CONFIG = ".dev43.toml"

H1 = re.compile(r"^#\s+(.*?)\s*$")
H2 = re.compile(r"^##\s+(.*?)\s*$")
H3 = re.compile(r"^###\s+(.*?)\s*$")
SUBHEAD = re.compile(r"^###+\s")
# A clause word on its own line: `Cases:`.
CLAUSE = re.compile(r"^([A-Z][A-Za-z -]*):\s*$")
# The title of a document: `# <domain>: <role>`.
TITLE = re.compile(r"^#\s+(.+?):\s+(.+?)\s*$")
GENERAL = "general"   # the segment of the anonymous section in a path
# The clause words of each document, in their order: those of the
# anonymous section, then those of a `##`, None when it has none. Each
# slot lists its words, one of them at most.
CLAUSES = {
    "readme": ([["Non-goals"], ["Depends on"], ["Documents"]], None),
    "model": ([], [["Part"], ["State", "Fields", "Entity", "One of", "Subset of"], ["Invariants"], ["Definitions"]]),
    "operations": ([["Part", "Default part"], ["Initial state"]],
                   [["Part"], ["Refines"], ["Inputs"], ["Definitions"], ["Cases"]]),
    "migrations": ([], [["Part"], ["After"], ["Earlier"], ["Cases"]]),
    "ui": ([["Part"], ["Default inputs"], ["Rules"], ["Default outcomes"], ["Default failure"]],
           [["Route", "Given"], ["Text"], ["View"], ["Rules"]]),
    "api": ([["Part"], ["Default inputs"], ["Format"], ["Invalid"], ["Default failure"], ["Default answers"]],
            [["Call", "Trigger"], ["Runs"], ["With"], ["Invalid"], ["Failure"], ["Answers"]]),
    "outbound": ([["Part"], ["Format"], ["Default failure"], ["Default delivery"]],
                 [["After", "For"], ["For each"], ["Request"], ["Answers"], ["Failure"], ["Delivery"]]),
    "protocols": ([], [["Goal"], ["How"], ["Breaks"]]),
    "contents": ([["Constraints"]], [["Goal"], ["Constraints"]]),
    "design": ([["Look"]], None),
    "scenarios": ([], [["Plays"], ["Start"], ["Steps"]]),
    "technical": ([["Stack"], ["Architecture"], ["Channels"], ["Conventions"], ["Test levels"], ["Test budget"],
                   ["Test rules"], ["Checks"]],
                  [["Instances"], ["Stack"], ["Conventions"]]),
    "security": ([["Assets"], ["Actors"], ["Trust"]], [["Exposes"], ["Threats"]]),
    "performance": ([["Sizes"], ["Load"], ["Measured"], ["Response times"]], None),
}
# The last clause of any section: what has its place in no other.
STATEMENTS = "Statements"
# The README.md of a folder of one kind, the map of its sections.
MAP_CLAUSES = ([["Sections"]], None)
# Those of an event of ui.md, a sub-section of its page, dialog or component.
EVENT_CLAUSES = [["On"], ["Does"], ["Invalid"], ["Outcomes"], ["Failure"]]
OUTCOME_CLAUSES = ("Invalid", "Outcomes", "Failure")
STATELESS = "Stores nothing."   # the description of a state that stores nothing
# letters of any script; ! = no test; an indented line without a list
# marker continues the line above
TAG = re.compile(r"^(?:\s*(?:[-*]\s+|\d+(?:\.\d+)*\.?\s+))?\[(!?)([^\W_][\w:-]*)\]")
# In an interface, cases with the same answer share its line: `- [member], [other]`.
MORE_TAG = re.compile(r"\s*,\s*\[(!?)([^\W_][\w:-]*)\]")
# A numbered item ends its number with a dot: a wrapped line may start with a number, "30 kg."
ITEM = re.compile(r"^\s*(?:[-*]|\d+(?:\.\d+)*\.)\s")
CITE = re.compile(r"(?<![\w/.:~<>%-])/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?(?:/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?)*")
# A citation in a test, in a comment: a quoted path is a string of the code, e.g. a route.
# a path relative to the section its line is under: ./view/title
RELATIVE = re.compile(r"(?<![\w/.:~<>%-])\./[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?(?:/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?)*")
TEST_CITE = re.compile(r"(?<![\w/.:~<>%'\"`-])/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?(?:/[a-z0-9][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?)*")
# A case a refinement lists: `[taken] /accounts/operations/sign-up/taken applies.`
APPLIES = re.compile(r"^\s*(?:[-*]\s+|\d+(?:\.\d+)*\.?\s+)?\[[^\]]+\]\s+(/\S+?)\s+applies\.?\s*$")
# A case of an operation: `2. [owner] When the item is not the user's.`
CASE = re.compile(r"^(?:(\d+)\.|[-*])\s+\[(!?[^\W_][\w-]*)\]\s*(.*)$")
# The head of a listed case: `<path> applies.` or `<path> applies, and:`.
LISTED = re.compile(r"^(/\S+?)\s+applies(\.|,\s*and:)\s*$")
COMPOUND = re.compile(r"^\s*[-*]\s+When\s+(?:all|any)\s+of:\s*$")
# A case left open, in partial mode: `When <condition>: unspecified.`,
# `Otherwise: unspecified.`, or its last item `- Unspecified.`; the line
# of an interface answering it: `[above-999] Unspecified.`
UNSPECIFIED_HEAD = re.compile(r"(?:^|:\s*)[Uu]nspecified\.\s*$")
UNSPECIFIED_ITEM = re.compile(r"^\s*[-*]\s+Unspecified\.\s*$")
UNSPECIFIED_LINE = re.compile(r"^\s*(?:[-*]\s+|\d+(?:\.\d+)*\.?\s+)?\[[^\]]+\]\s+Unspecified\.\s*$")
EFFECT_OR_RESULT = re.compile(r"\b(?:Effect|Result):")
# A run, on the Effect: line or as one of its items.
RUNS = re.compile(r"(?:Effect:\s*|^\s*[-*]\s+)runs\s+(/\S+)")
HTML_COMMENT = re.compile(r"<!--.*?-->")
INLINE_CODE = re.compile(r"`[^`]*`")
# A local name: `<session>`, or in a displayed text, "No task <number>.".
LOCAL_NAME = re.compile(r"<[^\W\d_][\w-]*>")
QUOTES = {'"': '"', "“": "”", "«": "»"}
# A typed name in backticks, a field, an input or a result: `user: /accounts/model/user`.
TYPED = re.compile(r"^[\w-]+:\s+(.+)$")
# A type in backticks alone in model.md: `- A \`/time/model/instant\`.`
WHOLE_PATH = re.compile(r"^/[a-z0-9][a-z0-9-]*(?:/[a-z0-9][a-z0-9-]*)*$")
BOLD = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)
# Inline code, which may wrap onto the next line.
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.DOTALL)
# The start of a signature or of a call: `expired(`.
CALLED = re.compile(r"([^\W\d_][\w-]*)\(")
FIELDS = re.compile(r"(?:\.[^\W\d_][\w-]*)*$")
# The documents that define or call definitions.
DEFINITION_USERS = {"model", "operations", "ui", "api", "outbound", "protocols", "security", "performance"}
# The typical plans of an increment of an outline that does not change docs/.
NO_PATCH_PLAN = re.compile(r"`(?:code-only|tests-only|fix|migrate)`")
# The changes a migration makes, each naming the path it replaces.
CHANGES = re.compile(r"^##\s+Changes of behavior\s*$")
# A done increment of an outline keeps its number: `<n>. <Name> done`.
DONE = re.compile(r"^\s*\d+\.\s+[^:]*\sdone\.?\s*$")
ENTRY = re.compile(r"^(\d+)\.\s")
PATCH = re.compile(r"^(\d+)\.patch$")
# The number of an increment starts at 1.
NUMBERED = re.compile(r"^([1-9][0-9]*)\.patch$")
CONFLICT = re.compile(rb"^(?:<{7}|>{7})(?: |\r?$)", re.MULTILINE)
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


def more_tags(text, pos):
    """The tags after the first, from pos, each (bang, tag), and where
    they end."""
    out = []
    while (m := MORE_TAG.match(text, pos)):
        out.append((m.group(1), m.group(2)))
        pos = m.end()
    return out, pos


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


def arguments(text, start):
    """The arguments of the parenthesis open at start, split at its
    commas, and the text after it; None when it is never closed."""
    args, begin, depth, quoted = [], start + 1, 0, False
    for k in range(start, len(text)):
        c = text[k]
        if c == '"':
            quoted = not quoted
        elif quoted:
            continue
        elif c == "(":
            depth += 1
        elif c == "," and depth == 1:
            args.append(text[begin:k].strip())
            begin = k + 1
        elif c == ")":
            depth -= 1
            if not depth:
                last = text[begin:k].strip()
                return args + [last] if args or last else [], text[k + 1:]
    return None


def signature(statement):
    """The name, the parameters and the result of a definition, from its
    statement: [<tag>] `<name>(<parameter>: <type>, ...): <type>`: ...;
    None in another form."""
    t = TAG.match(statement)
    code = t and re.match(r"\s*`([^`]+)`:", statement[t.end():])
    head = code and CALLED.match(code.group(1))
    parsed = head and arguments(code.group(1), head.end() - 1)
    result = parsed and re.match(r":\s+(\S.*)$", parsed[1])
    if not result:
        return None
    params = []
    for part in parsed[0]:
        if not TYPED.match(part) and params:
            params[-1] += ", " + part   # `one of a, b`
        else:
            params.append(part)
    if not all(TYPED.match(p) for p in params):
        return None
    return head.group(1), params, result.group(1)


def calls(code):
    """The (name, number of arguments) of a code span that is a call,
    which a field may follow, and of the calls among its arguments."""
    head = CALLED.match(code)
    parsed = head and arguments(code, head.end() - 1)
    if not parsed or not FIELDS.match(parsed[1]):
        return []
    return [(head.group(1), len(parsed[0]))] + [c for a in parsed[0] for c in calls(a)]


def code_spans(lines):
    """The (text, origin) of the inline code of lines, outside the
    fences; a span may wrap, within its item or paragraph."""
    blocks, code, fresh = [], False, True
    for text, origin in lines:
        if is_fence(text):
            code, fresh = not code, True
        elif code or not text.strip():
            fresh = True
        else:
            if fresh or ITEM.match(text) or text.startswith("#"):
                blocks.append([])
            blocks[-1].append((text, origin))
            fresh = False
    for block in blocks:
        joined = "\n".join(t for t, _ in block)
        for m in CODE_SPAN.finditer(joined):
            yield " ".join(m.group(2).split()), block[joined.count("\n", 0, m.start())][1]


# A tree maps a path relative to its root ("tasks/operations.md") to its
# lines, each a (text, origin) pair, origin being (file, line number).

def read_lines(path, label=None):
    text = path.read_text(encoding="utf-8")
    return [(t, (label or path.as_posix(), n)) for n, t in enumerate(text.splitlines(), 1)]


def is_read(rel):
    """Whether the script reads a file, its path relative to docs/: every
    .md, but in `_design/` only its general.md, the look rules."""
    folders, name = rel.parts[:-1], rel.name
    return name.endswith(".md") and ("_design" not in folders or
                                     (folders.index("_design") == len(folders) - 1 and name == GENERAL + ".md"))


def md_files(root):
    for p in sorted(root.rglob("*.md")):
        if is_read(p.relative_to(root)):
            yield p


def doc_parts(rel):
    """The domain, document kind and path of a document: a folder of one
    kind of document starts with `_`, and its paths drop the `_`
    (`tasks/_scenarios/checkout.md` is in /tasks, kind scenarios, at
    /tasks/scenarios/checkout). One of several interfaces of a kind has
    a name of its own: `api-worker.md` is of kind api, at /api-worker."""
    parts, k = document_parts(rel)
    name = parts[k].lstrip("_").lower()
    base = "/" + "/".join(parts[:k] + [name] + parts[k + 1:]).lower()
    return "/".join(parts[:k]), kind_of(name), base


def document_parts(rel):
    """The segments of a file, and which of them is its document."""
    parts = rel[:-3].split("/")
    return parts, next((k for k, x in enumerate(parts) if x.startswith("_")), len(parts) - 1)


def document_of(rel):
    """The path of the document a file is, or is a section of."""
    parts, k = document_parts(rel)
    return "/" + "/".join(parts[:k] + [parts[k].lstrip("_")]).lower()


INTERFACES = {"ui", "api", "outbound"}


def kind_of(name):
    """The kind of a document, from its name: api for `api-worker`."""
    kind, dash, own = name.partition("-")
    return kind if dash and own and kind in INTERFACES else name


def section_file(rel):
    """In a folder of one kind, `_<kind>/`: "map" for its README.md,
    "general" for its general.md, the anonymous section, "section" for
    any other file, one section under its # title; None elsewhere."""
    parts = rel.split("/")
    if len(parts) < 2 or not parts[-2].startswith("_"):
        return None
    name = parts[-1].lower()
    return "map" if name == "readme.md" else "general" if name == GENERAL + ".md" else "section"


def event_heading(text, kind, part):
    """The name of the event of ui.md a line is the heading of, or None:
    a `###`, or a `##` in a file of `_ui/`, whose title is its section."""
    m = H2.match(text) if part == "section" else H3.match(text) if part is None else None
    return m.group(1) if m and kind == "ui" else None


class Section:
    """A section of a document: the anonymous one (name None) or a `##`,
    or the one section of a file of a folder of one kind; or an event of
    ui.md. Its clauses: [(word, origin, lines)], the lines outside code,
    marks removed."""
    def __init__(self, rel, name, path, origin):
        self.rel, self.name, self.path, self.origin = rel, name, path, origin
        self.lines = []      # every line of the section, outside code, marks removed
        self.clauses = []    # (word, origin, [(text, origin)])
        self.prose = []      # the lines before its clauses, its description
        self.events = []     # its events, in ui.md, each a Section

    @property
    def description(self):
        return " ".join(self.prose)

    def add(self, text, origin):
        m = CLAUSE.match(text)
        if m:
            self.clauses.append((m.group(1), origin, []))
        elif self.clauses:
            self.clauses[-1][2].append((text, origin))
        elif text.strip():
            self.prose.append(text.strip())

    @property
    def general(self):
        return self.name is None

    def clause(self, word):
        """The lines of its clause word, [] without it."""
        return next((ls for w, _, ls in self.clauses if w == word), [])

    def has(self, word):
        return any(w == word for w, _, _ in self.clauses)


def doc_sections(rel, lines):
    """The sections of a document, the anonymous one first, at
    <path>/general, then each `##`; a file of a folder of one kind is one
    section, at its path, named by its title. An event is in the events of
    its section, whose lines hold its own."""
    domain, kind, base = doc_parts(rel)
    part = section_file(rel)
    if part == "section":
        first = next((t for t, _ in lines if t.strip()), "")
        m = TITLE.match(first)
        name = m.group(2) if m else rel.rsplit("/", 1)[-1][:-3]
        sec = Section(rel, name, base, lines[0][1] if lines else (rel, 1))
    else:
        sec = Section(rel, None, base if part else base + "/" + GENERAL, (rel, 1))
    out, code, comment, event = [sec], False, False, None
    for text, origin in lines:
        if is_fence(text):
            code = not code
            continue
        if code:
            continue
        if comment:
            comment = "-->" not in text
            continue
        if "<!--" in HTML_COMMENT.sub("", text):
            comment, text = True, text[:text.index("<!--")]
        text = HTML_COMMENT.sub("", text).rstrip()
        if H1.match(text) and not text.startswith("##"):
            continue
        m = H2.match(text)
        if m and part is None:
            sec = Section(rel, m.group(1), base + "/" + slug(m.group(1)), origin)
            out.append(sec)
            event = None
            continue
        name = event_heading(text, kind, part)
        if name and not sec.general:
            event = Section(rel, name, sec.path + "/" + slug(name), origin)
            sec.events.append(event)
            continue
        sec.lines.append((text, origin))
        (event or sec).add(text, origin)
    return out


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
        if not is_read(rel):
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


def git(*args, index=None, work=None, data=None, check=True):
    """Runs git at the git root, or on the files of another folder, work."""
    env = dict(os.environ)
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    if work:
        env |= {"GIT_DIR": str(git_paths()[0]), "GIT_WORK_TREE": str(work)}
    out = subprocess.run(["git", *args], cwd=work or TOP, env=env, capture_output=True,
                         input=os.fsencode(data) if isinstance(data, str) else data)
    if check and out.returncode:
        sys.exit(f"git {' '.join(args)}: {out.stderr.decode(errors='replace').strip()}")
    return out


def names_of(out):
    """The names in an output of git -z, which quotes none."""
    return [os.fsdecode(name) for name in out.stdout.split(b"\0")[:-1]]


def spec_mode():
    """The last Dev43-Specification trailer: partial or complete,
    complete when there is none."""
    if TOP is None:
        return "complete"
    out = git("log", "-1", "--grep=^Dev43-Specification:",
              "--format=%(trailers:key=Dev43-Specification,valueonly)", check=False)
    return out.stdout.decode().strip().splitlines()[-1].strip() if out.stdout.strip() else "complete"


def need_git():
    if TOP is None:
        sys.exit("Features need git: no git repository here.")


class TempIndex:
    """A temporary git index, read from a tree, or empty."""

    def __init__(self, tree=None):
        self.dir = tempfile.mkdtemp(prefix="dev43-index-")
        self.path = Path(self.dir) / "index"
        if tree:
            git("read-tree", tree, index=self.path)

    def __enter__(self):
        return self.path

    def __exit__(self, *exc):
        shutil.rmtree(self.dir, ignore_errors=True)


def write_tree(index):
    return git("write-tree", index=index).stdout.decode().strip()


def tree_of(names, work=None):
    """The tree of these files alone, as they are at the git root or in work."""
    with TempIndex() as index:
        git("update-index", "--add", "-z", "--stdin", index=index, work=work,
            data="".join(f"{name}\0" for name in sorted(names)))
        return write_tree(index)


def docs_tree():
    """The tree of docs/ alone, as it is in the worktree."""
    return tree_of(docs_files())


def worktree_tree():
    """The tree of HEAD with docs/ as it is in the worktree."""
    with TempIndex("HEAD") as index:
        git("add", "-A", "--", DOCS_GIT, index=index)
        return write_tree(index)


# The configuration of the user that would change what a patch gives.
APPLY = ("-c", "rerere.enabled=false", "-c", "apply.whitespace=nowarn", "-c", "apply.ignoreWhitespace=no", "apply")


def apply_args(patch="-"):
    return [f"--directory={PREFIX}"] * bool(PREFIX) + [str(patch.resolve()) if patch != "-" else patch]


def tree_with(tree, patch, leave=False):
    """The tree with the patch applied, each file as `git apply` does or else
    by a 3-way merge. When one finds no place: None, or with leave, the tree
    where its change is left to resolve."""
    data = patch.read_bytes()
    if not data.strip():
        return tree
    with TempIndex(tree) as index:
        def applies(change):
            return git(*APPLY, "--cached", *apply_args(), index=index, data=change, check=False).returncode == 0
        if applies(data):
            return write_tree(index)
        parts = re.split(rb"^(?=diff --git )", data, flags=re.MULTILINE)
        for change in parts[1:] or parts:   # the first is the text before the changes
            if not applies(change):
                merged = merge_change(write_tree(index), change, patch, leave)
                if merged is None:
                    return None
                git("read-tree", merged, index=index)
        return write_tree(index)


def merge_change(tree, change, patch, leave):
    """The tree with a change, of one file, applied by a 3-way merge. When it
    finds no place: None, or with leave, the tree where it is left to resolve,
    in conflict markers, else its hunks that fail in a .rej file, else the
    whole change in one."""
    name = None
    for way in ("--3way", "--reject", None):
        # in a folder of its own: even with --cached, the merge reads and writes files
        with TempIndex(tree) as index, tempfile.TemporaryDirectory(prefix="dev43-work-") as tmp:
            work = Path(tmp).resolve()
            if leave:   # the merge alone writes the files it needs
                git("checkout-index", "-a", "-f", "-u", index=index, work=work)
            applied = way and git(*APPLY, way, *apply_args(), index=index, work=work, data=change, check=False)
            if way == "--3way" and applied.returncode == 0:
                return write_tree(index)
            if not leave:
                return None
            name = name or changed_file(change, patch)
            file = work / name
            if not way:
                for parent in file.relative_to(work).parents:   # a file may stand where its folder was
                    if os.path.lexists(work / parent) and not is_folder(work / parent):
                        file = work / parent
                file.parent.mkdir(parents=True, exist_ok=True)
                if os.path.islink(f"{file}.rej") or os.path.isdir(f"{file}.rej"):   # the patch adds it
                    sys.exit(f"{patch.as_posix()} is not a valid patch: it changes {file.relative_to(work)}.rej")
                with open(f"{file}.rej", "ab") as rejected:
                    rejected.write(change)
            elif not has_conflict(file) and not os.path.lexists(f"{file}.rej"):
                continue
            return tree_of([p.relative_to(work).as_posix() for p in work.rglob("*") if not is_folder(p)], work)


def changed_file(change, patch):
    """The name of the file that a change of a patch is about."""
    stat = git(*APPLY, "--numstat", "-z", *apply_args(), data=change, check=False)
    names = names_of(stat)
    if stat.returncode or not names:
        sys.exit(f"{patch.as_posix()} is not a valid patch: {stat.stderr.decode(errors='replace').strip()}")
    # `<added> <deleted> <name>`, or for a renaming, the two names after it
    name = names[0].split("\t", 2)[2] or names[2]
    if name.startswith("/") or ".." in name.split("/"):   # --numstat alone accepts it
        sys.exit(f"{patch.as_posix()} is not a valid patch: it changes {name}")
    return name


def diff_trees(a, b):
    return git("diff-tree", "-p", "--no-ext-diff", "--binary", "--full-index", *[f"--relative={PREFIX}"] * bool(PREFIX),
               a, b, "--", DOCS_GIT).stdout


def changes(a, b):
    """The files of docs/ that differ between two trees: A for one that b
    adds, D for one it deletes, or another letter."""
    if a == b:
        return {}
    out = names_of(git("diff-tree", "-r", "-z", "--no-renames", "--name-status", a, b, "--", DOCS_GIT))
    return dict(zip(out[1::2], out[::2]))


def patches(feature, pattern=PATCH):
    """The patches of a feature, by increment number."""
    out = {}
    for p in feature.iterdir() if feature.is_dir() else []:
        m = pattern.match(p.name)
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


def is_folder(path):
    return path.is_dir() and not path.is_symlink()


def docs_files():
    """The files of docs/ in the worktree, but those git ignores; a .rej file,
    left by a patch, counts even ignored."""
    names = names_of(git("ls-files", "-co", "--exclude-standard", "-z", "--", DOCS_GIT))
    names += [p.relative_to(TOP).as_posix() for p in (TOP / DOCS_GIT).rglob("*.rej")]
    # git still lists the files of a folder that a symbolic link replaces
    real = {d for d in {(TOP / n).parent for n in names} if d.resolve() == d}
    return {n for n in names if (TOP / n).parent in real and os.path.lexists(TOP / n) and not is_folder(TOP / n)}


def has_conflict(path):
    try:
        return path.is_file() and not path.is_symlink() and bool(CONFLICT.search(path.read_bytes()))
    except OSError as e:
        sys.exit(f"{path}: {e.strerror}")


def unresolved():
    """The files of docs/ that a patch left to resolve, from the project."""
    return sorted(f.removeprefix(PREFIX) for f in docs_files() if f.endswith(".rej") or has_conflict(TOP / f))


def ignored_in_the_way(base, tree):
    """The files of docs/ that turning it from base into the tree would lose.
    Base holds every other file, so these are ignored by git."""
    changed, docs = changes(base, tree), TOP / DOCS_GIT
    found = set()
    for path in (TOP / name for name, how in changed.items() if how == "A"):
        for place in [*reversed([p for p in path.parents if docs in p.parents]), path]:
            if os.path.lexists(place) and not is_folder(place):   # the file itself, or one where its folder goes
                found.add(place)
                break
        else:
            if is_folder(path):
                found.update(p for p in path.rglob("*") if not is_folder(p))
    return {p.relative_to(TOP).as_posix() for p in found} - {name for name, how in changed.items() if how == "D"}


def set_docs(current, tree):
    """Turns docs/, whose tree is current, into that of the tree, writing only
    the files that differ; the index stays."""
    changed = changes(current, tree)
    for name in [n for n, how in changed.items() if how == "D"]:
        path = TOP / name
        path.unlink(missing_ok=True)
        for folder in path.parents:
            if folder == TOP / DOCS_GIT or any(folder.iterdir()):
                break
            folder.rmdir()
    with TempIndex(tree) as index:
        git("checkout-index", "-f", "-z", "--stdin", index=index,
            data="".join(f"{n}\0" for n, how in changed.items() if how != "D"))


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
        if any(has_conflict(TOP / f) for f in docs_files()):
            return "applied with conflict markers to resolve"
    git("apply", "--reject", *p, check=False)
    return "applied in part: the hunks that failed are in .rej files beside their files"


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


# The open patch is recorded in the git directory, as JSON: its feature, its
# number n, its stage, and the trees of docs/ before the opening (base), with
# the earlier patches (start), right after the opening (opened) and, once the
# edition ends, as edited. A reference to each tree keeps it from `git gc`.
TREES = ("base", "start", "opened", "edited")


@functools.cache
def git_paths():
    """The git directory, the record of the open patch of this project, and
    the folder of its references. The worktrees of a repository share the
    references, and the projects of a worktree share its git directory."""
    out = git("rev-parse", "--git-dir", "--git-common-dir").stdout
    own, common = (Path(TOP, os.fsdecode(line)).resolve() for line in out.splitlines())
    key = hashlib.sha256(os.fsencode(f"{os.path.relpath(own, common)}\0{PREFIX}")).hexdigest()[:16]
    return own, own / ("dev43-open" + f"-{key}" * bool(PREFIX)), f"refs/dev43/{key}"


def open_patch():
    """The record of the open patch, None when there is none."""
    marker = git_paths()[1]
    return {"stage": "editing"} | json.loads(marker.read_text()) if marker.exists() else None


def replace_file(path, data):
    """Writes the file in one step: a stop leaves the old one or the new one."""
    new = path.with_name(f".{path.name}.new")
    new.write_bytes(data)
    os.replace(new, path)


def record(state):
    _, marker, refs = git_paths()
    git("update-ref", "--stdin", data="".join(f"update {refs}/{k} {state[k]}\n" for k in TREES if k in state))
    replace_file(marker, json.dumps(state).encode())


def erase_record():
    _, marker, refs = git_paths()
    marker.unlink()
    # The patch is closed: a reference that stays only keeps its tree longer.
    git("update-ref", "--stdin", data="".join(f"delete {refs}/{k}\n" for k in TREES), check=False)


def stage_docs(start, opened):
    """Stages docs/ of start; the files that opened adds to it are marked as
    new, so that `git diff` shows them."""
    git("reset", "-q", start, "--", DOCS_GIT)
    added = [name for name, how in changes(start, opened).items() if how == "A"]
    if added:   # -f: the patch may add a file that git ignores
        git("--literal-pathspecs", "add", "-N", "-f", "--pathspec-from-file=-", "--pathspec-file-nul",
            data="".join(f"{name}\0" for name in added))


def unstage_docs():
    git("reset", "-q", "--", DOCS_GIT)


def feature_named(arg, root):
    """The name of the feature given by its name, or by the path of its folder
    from here; None when there is none."""
    if not arg:
        return None
    future = root / FUTURE
    path = Path(os.path.abspath(arg))
    if Path(arg).name == arg and arg != ".." and (future / arg / "BACKLOG.md").is_file():
        return arg
    if path.parent.resolve() == future.resolve() and (future / path.name / "BACKLOG.md").is_file():
        return path.name
    return None


def feature_dir(name):
    feature = Path(name)
    if not feature.is_dir() or feature.resolve().parent != FUTURE.resolve():
        feature = FUTURE / Path(name).name
    return feature


def cmd_open(args):
    need_git()
    state = open_patch()
    if state:
        name = f"{state['feature']}/{state['n']}.patch"
        sys.exit(f"{name} is open. Save or close it first." if state["stage"] == "editing" else
                 f"{name} is open, and its last command stopped before its end. Close it first.")
    if args.name is None:
        sys.exit(f"No feature {args.feature} in {FUTURE}/.")
    feature = FUTURE / args.name
    staged = git("diff", "--cached", "--quiet", "--", DOCS_GIT, check=False)
    if staged.returncode > 1:
        sys.exit(f"git diff: {staged.stderr.decode(errors='replace').strip()}")
    if staged.returncode:
        sys.exit(f"Changes of {DOCS}/ are staged. Commit or unstage them first.")
    left = unresolved()
    if left:
        sys.exit("Resolve first: " + ", ".join(left))
    ps = patches(feature, NUMBERED)
    n = args.n if args.n is not None else next(iter(ps), 1)
    base = start = docs_tree()
    for k in [k for k in ps if k < n]:
        start = tree_with(start, ps[k])
        if start is None:
            sys.exit(f"{ps[k].as_posix()} does not apply: open {k} first.")
    opened = tree_with(start, ps[n], leave=True) if n in ps else start
    # those of start too: git tracks them while the patch is open, and closing would delete them
    ignored = ignored_in_the_way(base, start) | ignored_in_the_way(base, opened)
    if ignored:
        sys.exit("The patches add files where git ignores yours. Move first: "
                 + ", ".join(sorted(f.removeprefix(PREFIX) for f in ignored)))
    state = {"feature": feature.as_posix(), "n": n, "base": base, "start": start, "opened": opened}
    record(state | {"stage": "opening"})
    set_docs(base, opened)
    stage_docs(start, opened)
    left = unresolved()
    record(state | {"stage": "editing"})
    print(f"Opened {feature.as_posix()}/{n}.patch{'' if n in ps else ' (new)'} on {DOCS}/ with the patches "
          f"before it. Edit {DOCS}/, then run save, or close to discard the edits.")
    if left:
        print("Changes found no place. Resolve, before save: " + ", ".join(left))


def cmd_save(args):
    need_git()
    state = open_patch()
    if not state:
        sys.exit("No feature is open.")
    feature, n = Path(state["feature"]), state["n"]
    patch = feature / f"{n}.patch"
    if state["stage"] != "editing":
        sys.exit(f"An earlier command stopped before its end: close {patch.as_posix()}.")
    if not (feature / "BACKLOG.md").is_file():
        sys.exit(f"The feature {feature.as_posix()} no longer exists: close its patch.")
    left = unresolved()
    if left:
        sys.exit("Resolve first: " + ", ".join(left))
    end = tree = docs_tree()
    diff = diff_trees(state["start"], end)
    written, clashing = {patch: diff}, None   # the patches by file, empty to remove
    for k, later in patches(feature, NUMBERED).items():
        if k <= n:
            continue
        after = tree_with(tree, later)
        if after is None:
            clashing = k, later
            break
        written[later] = diff_trees(tree, after)
        tree = after
    record(state | {"stage": "ending", "edited": end})
    for file, data in written.items():
        if data:
            replace_file(file, data)
        else:
            file.unlink(missing_ok=True)
    set_docs(end, state["base"])
    unstage_docs()
    erase_record()
    print(f"Saved {patch.as_posix()}" + ("" if diff else ": empty, removed") + f"; {DOCS}/ restored.")
    for file, data in written.items():
        if file != patch and not data:
            print(f"{file.as_posix()} has no change left: removed.")
    if clashing:
        print(f"{clashing[1].as_posix()} no longer applies: open {clashing[0]} and fix it.")


def cmd_close(args):
    need_git()
    state = open_patch()
    if not state:
        sys.exit("No feature is open.")
    current = docs_tree()
    if state["stage"] == "ending":
        discarded = state["edited"]
    elif current == state["base"] or state["stage"] == "editing" and current == state["opened"]:
        discarded = None
    else:
        discarded = current
    record({"edited": current} | state | {"stage": "ending"})
    set_docs(current, state["base"])
    unstage_docs()
    print(f"Closed {state['feature']}/{state['n']}.patch without saving; {DOCS}/ restored.")
    if discarded:
        print("Edits discarded. To recover them, open it again, then "
              f"`git restore --source={discarded} -- {shlex.quote(f':/{DOCS_GIT}')}`.")
    sys.stdout.flush()   # the answer comes before the record goes: it alone names the edits
    erase_record()


def cmd_integrate(args):
    need_git()
    if open_patch():
        sys.exit("A feature is open. Save or close it first.")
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
        self.refines = []    # (domain, refined path, own path, origin)
        self.types = []      # (path, origin): a path used as a type
        self.definitions = set()   # the paths of the definitions
        self.plays = []      # (scenario path, threat path, origin)
        self.parts = {}      # document of an interface -> [(path, origin)] of its Part:
        self.run_events = {}  # ui base -> the paths of its events that run or call something
        self.shared = {}     # ui base -> the tags of its Default outcomes: and Default failure:
        self.follows = set() # (path, origin) of the triggers of its events
        for rel, lines in tree.items():
            domain, kind, base = doc_parts(rel)
            if domain:
                parts = domain.split("/")
                for i in range(1, len(parts) + 1):
                    self.domains.add("/".join(parts[:i]))
            self.parse(rel, domain, kind, base, lines)
        for d in self.domains:
            self.targets.add("/" + d)
        self.roots = self.find_roots()
        self.root = self.roots[0] if len(self.roots) == 1 else None   # None: only its paths are of use
        self.technical = self.in_root("technical")   # how the software is built: it names the parts
        # a default outcome of ui.md is cited per run or call too
        for ui, events in self.run_events.items():
            for event in events:
                self.targets |= {event + "/" + tag for d in (ui, self.shared_by(ui)) for tag in self.shared.get(d, ())}

    def parse(self, rel, domain, stem, base, lines):
        part = section_file(rel)
        if part != "map":
            self.targets.add(base)
        # the anonymous section: <base>/general, or a file of a folder
        sec_path = base if part else base + "/" + GENERAL
        if part != "map":
            self.targets.add(sec_path)
        section, seen, code, span = None, {}, False, False
        clause = None   # the clause word the line is under
        parent = None   # in ui.md, the event the line is under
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
                t = TITLE.match(text)
                section = t.group(2) if t else m.group(1)
                self.sections.append((domain, stem, section, slug(section), origin, sec_path))
                continue
            if m:
                continue
            m = H2.match(text)
            if m and part is None:
                section, sec_path, seen, parent, clause = (m.group(1), base + "/" + slug(m.group(1)),
                                                           {}, None, None)
                self.targets.add(sec_path)
                self.sections.append((domain, stem, section, slug(section), origin, sec_path))
                continue
            event = event_heading(text, stem, part) if section else None
            if event:
                parent, clause = slug(event), None
                if (sec_path, parent) in seen:
                    report("paths", origin, f"event {event}: already the tag of an element, a rule or an event "
                           f"of this section, line {seen[sec_path, parent][1]}")
                seen[sec_path, parent] = origin
                self.targets.add(f"{sec_path}/{parent}")
                self.tags.append((f"{sec_path}/{parent}", origin, text, stem, False))
                continue
            m = CLAUSE.match(HTML_COMMENT.sub("", text).rstrip())
            if m:
                clause = m.group(1)
                continue
            if not span:
                self.typed(text, origin, rel, stem)
            plain, span = strip_code(text, span)
            item = ITEM.match(text) and not text[:1].isspace()
            if item and clause == "Depends on" and stem == "readme":
                self.depends.setdefault(domain, []).extend(
                    (c, origin) for c in CITE.findall(INLINE_CODE.sub("", text))[:1])
            if item and clause == "Plays" and stem == "scenarios":
                self.plays += [(sec_path, c, origin) for c in CITE.findall(INLINE_CODE.sub("", text))]
            if item and clause == "Refines" and stem == "operations" and section:
                for c in CITE.findall(text)[:1]:
                    self.refines.append((domain, c, sec_path, origin))
            for c in CITE.findall(plain):
                self.cites.append((c, origin, rel))
                if parent and clause == "On":
                    self.follows.add((c, origin))
            if item and clause == "Part" and stem in INTERFACES:
                self.parts.setdefault(document_of(rel), []).extend((c, origin) for c in CITE.findall(plain))
            anonymous = part == "general" or (part is None and section is None)
            ui = document_of(rel)
            if not (stem == "ui" and anonymous):
                # in the anonymous section of ui.md, ./ is the section that ran
                for c in RELATIVE.findall(plain):
                    self.cites.append((sec_path + c[1:], origin, rel))
            if parent and clause == "Does" and (RUN.search(plain) or CALLS.search(plain)):
                self.run_events.setdefault(ui, set()).add(sec_path + "/" + parent)
            m = TAG.match(text)
            if conditions.inside(text):
                if m and text[m.end():m.end() + 1] != "(":
                    report("paths", origin, f"[{m.group(2)}]: an item of \"any of:\" or \"all of:\" has no tag")
                m = None
            if m and m.group(2) == m.group(2).lower() and part != "map":
                found = [(m.group(1), m.group(2))]
                more = more_tags(text, m.end())[0]
                if stem in INTERFACES:
                    found += more
                elif more:
                    report("paths", origin, f"[{more[0][1]}]: several tags share a line only in "
                           "an interface, ui.md, api.md or outbound.md")
                stmt = self.statement(lines, i)
                for bang, raw in found:
                    tag = tag_slug(raw)
                    # an outcome follows its event
                    under = f"{sec_path}/{parent}" if parent else sec_path
                    if stem == "ui" and anonymous and clause in ("Default outcomes", "Default failure"):
                        self.shared.setdefault(ui, set()).add(tag)
                    key = (under, tag)
                    if key in seen:
                        report("paths", origin, f"tag [{raw}] already used in this section, line {seen[key][1]}")
                        continue
                    seen[key] = origin
                    path = under + "/" + tag
                    self.targets.add(path)
                    self.tags.append((path, origin, stmt, stem, bang == "!"))
                    if clause == "Definitions":
                        self.definitions.add(path)
                    _, params, result = signature(stmt) or (None, [], "")
                    for c in CITE.findall(" ".join([*params, result])):
                        self.cites.append((c, origin, rel))
                        self.types.append((c, origin))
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

    def find_roots(self):
        """The places everything else may cite: "", the top level, without
        a domain, else the domains that declare no domain. check_root
        reports when there is not exactly one. A folder without a document
        of its own is none of them."""
        if not self.domains:
            return [""]
        return sorted({doc_parts(rel)[0] for rel in self.tree} - {"", *(d for d, deps in self.depends.items() if deps)})

    def in_root(self, name):
        """The path of a document of the root, None without a root."""
        return None if self.root is None else f"/{self.root}/{name}" if self.root else f"/{name}"

    def shared_by(self, document):
        """The document of the root that holds for an interface, the one of
        the same name: /common/ui-admin for /tasks/ui-admin; None for its
        own."""
        path = self.in_root(document.rsplit("/", 1)[-1])
        return None if document == path else path

    def deps(self, domain):
        """The domains a domain depends on, the root included, declared or
        not."""
        out = [self.domain_of(c) or c.strip("/") for c, _ in self.depends.get(domain, [])]
        return out + [self.root] if domain and self.root and self.root not in (domain, *out) else out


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


def check_form(index):
    """Every document: its title from its path, then sections holding only
    a description, one paragraph, then clauses of its words, in order, then
    Statements:, each once, each followed by a list; no ### heading but the events of ui.md,
    no table, no ## named General; a file of a folder of one kind is one
    section. The top-level README.md has a description and Non-goals:. No domain has the
    name of a document."""
    for d in sorted(index.domains):
        if kind_of(d.split("/")[-1].lower()) in CLAUSES:
            origin = next((rel, 1) for rel in sorted(index.tree) if rel.startswith(d + "/"))
            report("form", origin, f"the domain /{d} has the name of a document: its paths would have two readings")
    software = {}   # the software's name in the titles of the top level -> origin
    for rel, lines in sorted(index.tree.items()):
        domain, kind, _ = doc_parts(rel)
        part = section_file(rel)
        words = MAP_CLAUSES if part == "map" else CLAUSES.get(kind)
        if words is None:   # a document the form does not list is not checked
            continue
        name = form_title(rel, domain, part, lines)
        if name and not domain:
            software.setdefault(name, lines[0][1] if lines else (rel, 1))
        form_sections(kind, words, part, lines)
        if kind == "readme" and not domain and part is None and not doc_sections(rel, lines)[0].prose:
            report("form", lines[0][1] if lines else (rel, 1), "the top-level README.md starts with a description: "
                   "what the software is for")
        if kind == "readme" and not domain and part is None and not doc_sections(rel, lines)[0].has("Non-goals"):
            report("form", lines[0][1] if lines else (rel, 1), "the top-level README.md has Non-goals:, the needs "
                   "ruled out")
    if len(software) > 1:
        for name, origin in software.items():
            others = ", ".join(n for n in software if n != name)
            report("form", origin, f"the top level is named {name} here, {others} elsewhere")


def form_title(rel, domain, part, lines):
    """The title `# <domain>: <role>`; the name of the software at the
    top level, else None."""
    first = next(((t, o) for t, o in lines if t.strip()), None)
    if first is None:
        return None
    text, origin = first
    stem = rel.rsplit("/", 1)[-1][:-3]
    document = document_of(rel).rsplit("/", 1)[-1]
    role = (f"{document} index" if part == "map" else stem if part
            else "index" if stem.lower() == "readme" else document)
    m = TITLE.match(text)
    if not m or (domain and slug(m.group(1)) != slug(domain.split("/")[-1])) or slug(m.group(2)) != slug(role):
        name = domain.split("/")[-1].capitalize() if domain else "<software>"
        report("form", origin, f"the title is not `# {name}: {role}`")
        return None
    return m.group(1)


def form_sections(kind, words, part, lines):
    anonymous, named = words
    section, origin, used, code, comment, pending, table = None, None, [], False, False, None, False
    if part == "section":
        section, origin = "", lines[0][1] if lines else None
    anonymous, named = [*anonymous, [STATEMENTS]], [*(named or []), [STATEMENTS]] if named is not None else None
    slots = named if part == "section" else anonymous
    event, prose, blank = None, None, True   # prose: the origin of the last line of the description

    def close(before_event=False):
        if pending:
            report("form", pending[1], f"{pending[0]}: has no list")
        if kind == "operations" and section is not None and "Cases" not in used:
            report("form", origin, f"operation {section} has no Cases:")
        # a part, a state that stores nothing: their description is enough
        elif (section is not None and event is None and not used and not before_event
              and kind not in ("operations", "model", "technical")):
            report("form", origin, f"section {section} has no clause" if section else "the section has no clause")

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
        if "<!--" in HTML_COMMENT.sub("", text):
            comment, text = True, text[:text.index("<!--")]
        text = HTML_COMMENT.sub("", text).rstrip()
        was_blank, blank = blank, not text
        if not text or H1.match(text):
            continue
        if text.lstrip().startswith("|"):
            if not table:
                report("form", o, "a table; write a list")
            table = True
            continue
        table = False
        name = event_heading(text, kind, part)
        if name:
            if section is None:
                report("form", o, "an event is under its page, dialog or component")
            close(before_event=True)
            event, used, pending, prose, slots = name, [], None, None, EVENT_CLAUSES
            continue
        m = H2.match(text)
        if m and part:
            report("form", o, "a ## heading; a file of a folder of one kind is one section")
            continue
        if m:
            close()
            section, origin, used, pending, event, prose = m.group(1), o, [], None, None, None
            if named is None:
                report("form", o, f"a ## heading; {kind}.md has only its anonymous section")
            elif slug(section) == GENERAL:
                report("form", o, "a ## named General; what holds for the whole document is "
                       "in its anonymous section")
            slots = named or []
            continue
        if SUBHEAD.match(text):
            report("form", o, "a ### heading; only an event of ui.md is a sub-section, a ## in _ui/")
            continue
        if ITEM.match(text):
            if not used:
                report("form", o, "a list outside a clause")
            pending = None
            continue
        if text.startswith((" ", "\t")):
            continue   # the rest of an item
        m = CLAUSE.match(text)
        if not m and not used:
            if TAG.match(text):
                report("form", o, "a tag in a description: a behavior is an item of a clause")
            elif prose and was_blank:
                report("form", o, "a description is one paragraph")
            prose = o
            continue
        if not m:
            report("form", o, "a line outside a list is a clause word on its own line, `Cases:`; a description "
                   "comes before the clauses")
            continue
        if pending:
            report("form", pending[1], f"{pending[0]}: has no list")
        word = m.group(1)
        pending = (word, o)
        rank = next((k for k, slot in enumerate(slots) if word in slot), None)
        if word in used:
            report("form", o, f"{word}: twice in this section")
        elif rank is None:
            where = "an event" if event else "the anonymous section" if section is None else "a section"
            allowed = [w for slot in slots for w in slot]
            report("form", o, f"{word}: is no clause of {where} of {kind}; its clauses: {', '.join(allowed)}")
        else:
            ranks = {w: next((k for k, slot in enumerate(slots) if w in slot), None) for w in used}
            same = [w for w in used if ranks[w] == rank]
            later = [w for w in used if ranks[w] is not None and ranks[w] > rank]
            if same:
                report("form", o, f"{word}: one of {', '.join(slots[rank])} per section, not with {same[0]}:")
            elif later:
                report("form", o, f"{word}: comes before {later[-1]}:")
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


def check_root(index):
    """Each domain declared exists, the dependencies have no cycle, and with
    domains, one only declares none, the root. Whether there is a root: the
    other checks need it."""
    for d, deps in index.depends.items():
        for c, origin in deps:
            if c.strip("/") not in index.domains:
                report("depends", origin, f"{c} is not a domain")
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
    if index.root is not None:
        return True
    top = (index.tree.get("README.md") or [("", (DOCS.as_posix(), 0))])[0][1]
    if index.roots:
        names = ", ".join(f"/{d}" + ("" if f"{d}/README.md" in index.tree else " (no README.md)") for d in index.roots)
        report("depends", top, f"no root: {names} declare no domain, and only one may; the others declare it. "
               "Nothing else is checked")
    else:
        report("depends", top, "no root: every domain declares another, and one must declare none. "
               "Nothing else is checked")
    return False


def check_depends(index):
    if index.domains:
        first = {}   # domain -> its README.md, else its first document
        for rel in sorted(index.tree, key=lambda r: (doc_parts(r)[1] != "readme", r)):
            first.setdefault(doc_parts(rel)[0], rel)
        for d, rel in sorted(first.items()):
            if d and d != index.root and not any(c.strip("/") == index.root for c, _ in index.depends[d]):
                report("depends", (rel, 1), f"/{d} does not declare /{index.root}, the root, which every domain "
                       "depends on")
        declared = {c.strip("/") for c, _ in index.depends.get("", [])}
        top = next((o for _, o in index.tree.get(first.get("")) or []), (DOCS.as_posix(), 0))
        for d in sorted(first.keys() - declared - {""}):
            report("depends", top, f"the top level does not declare /{d}: it "
                   "declares every domain")
    for path, origin, rel in index.cites:
        if doc_parts(rel)[1] == "operations":
            d = index.domain_of(path)
            if kind_of(path.strip("/")[len(d):].strip("/").split("/")[0]) in INTERFACES:
                report("depends", origin, f"{path}: an operation never cites an interface")
        if rel == "BACKLOG.md":   # the outline spans the domains
            continue
        own = doc_parts(rel)[0]
        target = index.domain_of(path)
        if not own:   # the top level may depend on every domain
            continue
        if not target:
            report("depends", origin, f"{path}: no domain depends on the top level")
        elif target != own and target not in index.deps(own):
            report("depends", origin, f"{path}: /{own} is the root, and cites no other domain" if own == index.root
                   else f"{path}: /{own} does not declare /{target}")
    for domain, path, own, origin in index.refines:
        target = index.domain_of(path)
        ok = (path in index.targets
              and path.startswith(f"/{target}/operations/" if target else "/operations/")
              and target and target != domain and (not domain or target in index.deps(domain)))
        if not ok:
            report("depends", origin, f"Refines: {path} is not an operation of a domain it depends on")


def check_reach(index):
    """A notice: the operations no interface runs, no `Effect:` line runs
    and no operation refines. A refinement runs with the operation it
    refines. And the calls only the parts make, which none makes."""
    interfaces = ("ui", "api")
    if not any(doc_parts(rel)[1] in interfaces for rel in index.tree):
        return
    ops = {}
    for domain, stem, name, s, origin, _ in index.sections:
        if stem == "operations":
            ops["/" + (domain + "/" if domain else "") + "operations/" + s] = origin
    # a trigger follows an operation, and does not run it
    run = {c for c, origin, rel in index.cites
           if doc_parts(rel)[1] in interfaces and (c, origin) not in index.follows}
    for rel, lines in index.tree.items():
        if doc_parts(rel)[1] == "operations":
            run |= {m.group(1).rstrip(".,") for text, _ in lines for m in RUNS.finditer(text)}
    reached = {p for p in ops if any(c == p or c.startswith(p + "/") for c in run)}
    reached |= {path for _, path, _, _ in index.refines}
    while True:
        more = {own for _, path, own, _ in index.refines if path in reached} - reached
        if not more:
            break
        reached |= more
    for path, origin in ops.items():
        if path not in reached:
            notices.append(("reach", origin[0], origin[1],
                            f"{path} is run by no ui.md or api.md, by no Effect: line, "
                            "and refined by no operation"))
    made = {c for c, origin, rel in index.cites
            if doc_parts(rel)[1] in ("ui", "outbound") and (c, origin) not in index.follows}
    for path, call in api_calls(index, interface_sections(index.tree)).items():
        if call.internal and path not in made:
            notices.append(("reach", *call.sec.origin, f"{path} has no Call: nor Trigger:, and no part makes it"))


class Operation:
    def __init__(self, domain, name, path, origin):
        self.domain, self.name, self.path, self.origin = domain, name, path, origin
        self.refines = None     # (path, origin)
        self.inputs = []        # names
        self.has_cases = False
        self.cases = []         # Case
        self.earlier = None     # origin of its Earlier: line, in migrations.md
        self.after = []         # (path, origin) of its After: line, in migrations.md
        self.labels = []        # (label, origin)
        self.parts = []         # (path, origin) of its own Part:
        self.lines = []         # every line of its section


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

    @property
    def unspecified(self):
        return bool(UNSPECIFIED_HEAD.search(self.head) or any(UNSPECIFIED_ITEM.match(t) for t in self.items))


def parse_operations(tree, document="operations"):
    """The operations of every operations.md, by path; with document
    "migrations", the migrations of every migrations.md."""
    ops = {}
    for rel, lines in tree.items():
        if doc_parts(rel)[1] != document:
            continue
        domain = doc_parts(rel)[0]
        for sec in doc_sections(rel, lines):
            if sec.general:
                continue
            op = Operation(domain, sec.name, sec.path, sec.origin)
            op.parts, op.lines = part_items(sec), sec.lines
            ops[op.path] = op
            for word, origin, body in sec.clauses:
                op.labels.append((word, origin))
                op.has_cases = op.has_cases or word == "Cases"
                if word == "Earlier":
                    op.earlier = origin
                elif word == "After":
                    op.after = [(c, o) for t, o in body if ITEM.match(t) for c in CITE.findall(t)]
                elif word == "Refines":
                    first = next(((c, o) for t, o in body if ITEM.match(t) for c in CITE.findall(t)), None)
                    op.refines = first or op.refines
                elif word == "Inputs":
                    for t, _ in body:
                        m = re.match(r"^[-*]\s+`([\w-]+):", t)
                        if m:
                            op.inputs.append(m.group(1))
                elif word == "Cases":
                    for t, o in body:
                        if not t.strip():
                            continue
                        m = CASE.match(t)
                        if m:
                            op.cases.append(Case(m.group(1), m.group(2).lstrip("!"), m.group(3).strip(), o))
                        elif op.cases and t[:1].isspace():
                            case = op.cases[-1]
                            if ITEM.match(t) or case.items:
                                case.items.append(t)
                            else:   # the head wraps onto this line
                                case.head = (case.head + " " + t.strip()).strip()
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
            return
        if cases[0].head.startswith("Otherwise"):
            report(check, cases[0].origin, f"{op.path}: Otherwise follows other cases")
            return
    for k, case in enumerate(cases):
        last = k == len(cases) - 1
        where = f"{op.path}/{slug(case.tag)}"
        if case.unspecified and EFFECT_OR_RESULT.search(case.body):
            report(check, case.origin, f"{where}: an unspecified case has no Effect: or Result:")
        if case.cited:
            if case.adds and not case.items:
                report(check, case.origin, f"{where}: applies, and: is followed by its Effect:")
            continue
        if case.head.startswith("Otherwise") and not last:
            report(check, case.origin, f"{where}: Otherwise is the last case")
        if case.head.startswith(("When ", "Otherwise")):
            if EFFECT_OR_RESULT.search(case.head):
                report(check, case.origin, f"{where}: Effect: and Result: are items under the guard")
                continue
            end = ":" if case.items else "."
            if not case.head.endswith(end):
                report(check, case.origin,
                       f"{where}: the guard ends with {end!r}, " + ("items follow" if case.items else "no item follows"))
        elif not case.number:
            continue    # a single case needs no guard
        elif case.head:
            report(check, case.origin, f"{where}: a numbered case starts with its guard")
        elif not case.items or not COMPOUND.match(case.items[0]):
            report(check, case.origin, f"{where}: its first item is - When all of: or - When any of:")


def case_at(ops, path):
    """The case at path, of an operation of ops, or None."""
    op, _, tag = path.rpartition("/")
    return next((c for c in ops[op].cases if slug(c.tag) == tag), None) if op in ops else None


def result_names(case):
    """The names of the values a case returns."""
    _, _, result = case.body.partition("Result:")
    return re.findall(r"`([\w-]+):\s", result)


def check_operations(index):
    """The form of the cases of operations.md, and of the refinements."""
    ops = parse_operations(index.tree)
    partial = None
    for op in ops.values():
        check_case_form(op)
        for case in op.cases:
            if case.unspecified and not case.cited:
                partial = spec_mode() == "partial" if partial is None else partial
                if not partial:
                    report("operations", case.origin, f"{op.path}/{slug(case.tag)}: unspecified only in "
                           "partial mode, the last Dev43-Specification trailer partial")
    check_operation_parts(index, ops)
    states = model_states(index)
    for (document, _), secs in interface_sections(index.tree, {"operations"}).items():
        if states.get(doc_parts(secs[0].rel)[0]) and not any(s.general and s.has("Initial state") for s in secs):
            lines = index.tree[secs[0].rel]
            report("operations", lines[0][1] if lines else secs[0].origin,
                   f"{document} has no Initial state:, and its domain has a state")
    for op in ops.values():
        if not op.refines or op.refines[0] not in ops:
            continue
        base = ops[op.refines[0]]
        if op.path.rsplit("/", 1)[-1] != base.path.rsplit("/", 1)[-1]:
            report("operations", op.refines[1], f"{op.path}: a refinement has the name of the operation "
                   f"it refines, {base.name}")
            continue
        for name in base.inputs:
            if name not in op.inputs:
                report("operations", op.refines[1], f"{op.path} does not name the input {name} of {base.path}")
        for name in op.inputs:
            if name not in base.inputs:
                report("operations", op.refines[1], f"{op.path}: a refinement adds no input, not {name}")
        for case in op.cases:
            if not case.cited:
                report("operations", case.origin, f"{op.path}: a refinement adds no case, not [{case.tag}]")
        listed = [c for c in op.cases if c.cited]
        k = 0
        for refined in base.cases:
            stating = refined.cited or f"{base.path}/{slug(refined.tag)}"
            if k == len(listed) or listed[k].cited != stating:
                report("operations", op.refines[1], f"{op.path} does not list {stating}, in order")
                continue
            case, stated = listed[k], case_at(ops, stating) or refined
            k += 1
            if slug(case.tag) != slug(refined.tag):
                report("operations", case.origin, f"{op.path}: {stating} keeps its tag [{refined.tag}]")
            if case.adds and stated.unspecified:
                report("operations", case.origin, f"{op.path}: {stating} is unspecified: applies. alone")
            for name in result_names(case):
                if name not in result_names(stated):
                    report("operations", case.origin, f"{op.path}: a refinement adds no result, not {name}")
        for case in listed[k:]:
            report("operations", case.origin, f"{op.path}: {case.cited} is not the next case of {base.path}")


def part_items(sec, word="Part"):
    """The (path, origin) of the items of Part: or Default part:."""
    return [(c, o) for t, o in sec.clause(word) for c in CITE.findall(t)]


def operation_homes(index, ops):
    """Each operation -> the parts it is on: its own Part:, else that of
    the anonymous section of its document, or its default."""
    whole = {}   # document -> its parts
    for (document, _), secs in interface_sections(index.tree, {"operations"}).items():
        whole[document] = {c for s in secs if s.general for w in ("Part", "Default part") for c, _ in part_items(s, w)}
    homes = {path: {c for c, _ in op.parts} or whole.get(path.rpartition("/")[0], set()) for path, op in ops.items()}
    return {path: home for path, home in homes.items() if home}


def model_states(index):
    """domain -> its states, the sections of its model with State:."""
    return {doc_parts(secs[0].rel)[0]: [s for s in secs if s.has("State")]
            for secs in interface_sections(index.tree, {"model"}).values()}


def check_operation_parts(index, ops):
    """With several parts: each operations.md has Part: or Default part:,
    and an operation its own only when it is on another; an operation
    names only the states of its part, none when it has several; those of
    one transition are on the same part."""
    if not software_parts(index):
        return
    defaults = {}   # document -> its Default part:, None without one
    for (document, _), secs in interface_sections(index.tree, {"operations"}).items():
        general = next((s for s in secs if s.general), None)
        default = part_items(general, "Default part") if general else []
        defaults[document] = {c for c, _ in default} or None
        if not default and not (general and part_items(general)):
            report("operations", (general or secs[0]).origin, f"{document}: with several parts, it has Part:, or "
                   "Default part: when some operations are on another")
        if len(default) > 1:
            report("operations", default[1][1], f"{document}: Default part: names one part")
    for path, op in ops.items():
        default = defaults.get(path.rpartition("/")[0])
        if op.parts and not default:
            report("operations", op.parts[0][1], f"{path}: an operation has its Part: only when the document has "
                   "Default part:")
        elif op.parts and {c for c, _ in op.parts} == default:
            report("operations", op.parts[0][1], f"{path}: its Part: is the default one")
    homes, states = operation_homes(index, ops), model_states(index)
    for path, home in homes.items():
        op, named = ops[path], {}   # state -> origin of its first use
        for domain in dict.fromkeys([op.domain, *(index.deps(op.domain) if op.domain else states)]):
            for state in states.get(domain, []):
                name = slug(state.name)
                fields = {m.group(1) for t, _ in clause_items(state.clause("State"))
                          if (m := re.match(r"[-*]\s+`([\w-]+):", t))}
                for code, origin in code_spans(op.lines) if name not in map(slug, op.inputs) else []:
                    if any(m.group(1) in fields for m in
                           re.finditer(rf"(?<![\w.<>/-]){re.escape(name)}\.([\w-]+)", code)):
                        named.setdefault(state, origin)
        for state, origin in named.items():
            on = {c for c, _ in part_items(state)}
            if len(home) > 1:
                report("operations", origin, f"{path} names the state {state.path}: an operation on several parts "
                       "uses no state")
            elif on and on != home:
                report("operations", origin, f"{path} is on {', '.join(sorted(home))}, and the state {state.path} "
                       f"on {', '.join(sorted(on))}: an operation uses the state of its own part")
    together = [(own, path, origin) for _, path, own, origin in index.refines]
    together += [(op.path, m.group(1).rstrip(".,;"), case.origin) for op in ops.values() for case in op.cases
                 for text in [case.head] + case.items for m in RUNS.finditer(text)]
    for own, path, origin in together:
        if own in homes and path in homes and homes[own] != homes[path]:
            report("operations", origin, f"{own} is on {', '.join(sorted(homes[own]))}, and {path} on "
                   f"{', '.join(sorted(homes[path]))}: operations of the same transition are on the same part")


def check_migrations(index):
    """The form of migrations.md: next to a model.md; each migration
    After:, then Earlier:, then Cases: in the form of operations.md,
    with no input, no result, no unspecified case and no refinement; it
    calls nothing and runs nothing; After: cites only migrations, with no
    cycle; in a domain, exactly one migration cites none of its own
    domain, the first."""
    for rel, lines in index.tree.items():
        domain, kind, base = doc_parts(rel)
        if kind == "migrations" and (domain + "/model.md").lstrip("/") not in index.tree:
            report("migrations", (rel, 1), f"{base}: migrations.md is next to a model.md")
        if kind != "migrations":
            continue
        for sec in doc_sections(rel, lines):
            for code, origin in code_spans(sec.lines):
                # any call, defined or not: a released migration is frozen,
                # and its findings do not depend on a later model
                for name, _ in calls(code)[:1]:
                    report("migrations", origin, f"{sec.path}: a migration calls no definition, not `{name}(...)`; "
                           "write out the rule")
    migs, states = parse_operations(index.tree, "migrations"), model_states(index)
    for mig in migs.values():
        check_case_form(mig, "migrations")
        if not mig.parts and len({c for s in states.get(mig.domain, []) for c, _ in part_items(s)}) > 1:
            report("migrations", mig.origin, f"{mig.path}: /{mig.domain} has states on several parts: a migration "
                   "has Part:, the one whose data it changes")
        order = [name for name, _ in mig.labels]
        if "Earlier" not in order:
            report("migrations", mig.origin, f"{mig.path} has no Earlier:")
        for name, origin in mig.labels:
            if name in ("Inputs", "Definitions"):
                report("migrations", origin, f"{mig.path}: a migration has no {name}:")
        known = [n for n in order if n in ("After", "Earlier", "Cases")]
        if known != [n for n in ("After", "Earlier", "Cases") if n in known]:
            report("migrations", mig.origin, f"{mig.path}: After:, Earlier:, then Cases:, in this order")
        if mig.refines:
            report("migrations", mig.refines[1], f"{mig.path}: a migration refines nothing")
        for case in mig.cases:
            if any(re.search(r"\bResult:", t) for t in [case.head] + case.items):
                report("migrations", case.origin, f"{mig.path}/{slug(case.tag)}: a migration has no Result:")
            if case.unspecified:
                report("migrations", case.origin, f"{mig.path}/{slug(case.tag)}: a migration has no unspecified case")
            for path in RUN.findall(case.body):
                report("migrations", case.origin, f"{mig.path}/{slug(case.tag)}: a migration runs no operation, "
                       f"not {path}; write out the effect")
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
    firsts = {}
    for mig in migs.values():
        if not any(p in migs and migs[p].domain == mig.domain for p, _ in mig.after):
            firsts.setdefault(mig.domain, []).append(mig)
    for domain, found in sorted(firsts.items()):
        if len(found) > 1:
            names = ", ".join(m.path for m in found)
            report("migrations", found[1].origin,
                   f"/{domain}: only the first migration cites none of its domain in After:; here {names}")


# Interfaces: ui.md, api.md and outbound.md, each a file or a folder

RUN = re.compile(r"\b[Rr]uns\s+(/[a-z0-9][a-z0-9/-]*[a-z0-9])")
CALLS = re.compile(r"\b[Cc]alls\s+(/[a-z0-9][a-z0-9/-]*[a-z0-9])")
ITEM_HEAD = re.compile(r"^(?:[-*]|\d+(?:\.\d+)*\.)\s+")
LEAD_TAG = re.compile(r"^\[!?([^\W_][\w:-]*)\]")
LEAD_SPACE = re.compile(r"\s*")
CITED_TAG = re.compile(r"\[!?([^\W_][\w:-]*)\](?!\()")
QUOTED = re.compile(r"\"[^\"]*\"|“[^”]*”")
GIVEN_INPUT = re.compile(r"`([\w-]+):")
ROUTE_VALUE = re.compile(r"<([\w-]+)>")
NAMED_INPUT = re.compile(r"^`([\w-]+)`:")
UI_KIND = re.compile(r"^(?:Page|Dialog|Component)\s+\S")
PATH = re.compile(r"(?<![\w/.`])(/[a-z0-9][a-z0-9/-]*[a-z0-9])")


class Item:
    """A list item, its wrapped lines joined, or a line of prose (indent
    None). raw is its tag as written, without !; tags, each of its tags
    as (raw, untested), several when cases share the line."""
    def __init__(self, indent, numbered, raw, text, origin, tags=()):
        self.indent, self.numbered, self.raw, self.text, self.origin = indent, numbered, raw, text, origin
        self.tags = list(tags)


def interface_sections(tree, kinds=INTERFACES):
    """(document, kind) -> its sections, the anonymous ones included, for
    every document of kinds, by default ui.md, api.md, outbound.md, and
    their folders."""
    out = {}
    for rel, lines in sorted(tree.items()):
        domain, kind, base = doc_parts(rel)
        if kind not in kinds or section_file(rel) == "map":
            continue
        out.setdefault((document_of(rel), kind), []).extend(doc_sections(rel, lines))
    return out


# The line of an outcome of Invalid: with a condition: `When \`b\` is 0:`.
CONDITION = re.compile(r"^When\s+\S.*:$")
# The same in api.md, its answer after it: `When \`b\` is 0: 422.`
CONDITION_ANSWER = re.compile(r"^When\s+\S.*?:\s+\S")


def items(lines):
    out, blank, conditions = [], True, Conditions()
    for text, origin in lines:
        if not text.strip():
            conditions.inside(text)
            blank = True
            continue
        if ITEM.match(text):
            body = ITEM_HEAD.sub("", text.strip())
            t = None if conditions.inside(text) else LEAD_TAG.match(body)
            tags, end = [], 0
            if t:
                more, end = more_tags(body, t.end())
                tags = [(t.group(1), body.startswith("[!"))] + [(r, b == "!") for b, r in more]
                end = LEAD_SPACE.match(body, end).end()
            out.append(Item(len(text) - len(text.lstrip()), text.strip()[0].isdigit(),
                            t and t.group(1), body[end:] if t else body, origin, tags))
        elif out and out[-1].indent is not None and text[:1].isspace() and not blank:
            out[-1].text += " " + text.strip()
        else:
            out.append(Item(None, False, None, text.strip(), origin))
        blank = False
    return out


def contents(its):
    """The answers in the items of a clause: tag -> the texts of its line
    and of the items under it."""
    out, level, texts = {}, None, []
    for it in (it for it in its if it.indent is not None):
        level = it.indent if level is None else level
        if it.indent <= level:
            texts = []
            out.update((tag_slug(r), texts) for r, _ in it.tags)
        if it.text.strip():
            texts.append(it.text.strip())
    return out


GO_ROUTE = re.compile(r"\b[Gg]oes to `(/[^`]*)`")


def route_key(route):
    """A route without its query, the names of its values left out."""
    return re.sub(r"<[^<>]*>", "<>", re.split(r"[?#]", route)[0]).rstrip("/") or "/"


def check_routes(secs):
    """`goes to `<route>`` gives the route of a page, of any domain."""
    known = {route_key(m.group(1)[1:-1]) for s in secs for it in items(s.clause("Route"))
             if (m := re.search(r"(`/[^`]*`)", it.text))}
    for s in secs:
        goes = [s.clause(clause) for clause in ("Default outcomes", "Default failure")]
        goes += [body for e in s.events for word, _, body in e.clauses if word != "On"]
        for it in (it for body in goes for it in items(body)):
            for route in GO_ROUTE.findall(it.text):
                if route_key(route) not in known:
                    report("interfaces", it.origin, f"goes to `{route}`: no page has this route")


def general_of(secs):
    """The cases the defaults of the anonymous sections answer, each tag
    with its contents, and the inputs that have a default."""
    gen = [s for s in secs if s.general]
    tags = {}
    for s in gen:
        for clause in ("Default outcomes", "Default answers"):
            tags.update(contents(items(s.clause(clause))))
    inputs = {slug(m.group(1)) for s in gen for it in items(s.clause("Default inputs"))
              if it.indent == 0 and (m := NAMED_INPUT.match(it.text))}
    return tags, inputs


def default_contents(secs, word):
    """What a default of the anonymous sections says, by tag: {} without
    it."""
    return {tag: texts for s in secs if s.general
            for tag, texts in contents(items(s.clause(f"Default {word.lower()}"))).items()}


def default_tags(secs, word):
    """The tags of a default of the anonymous sections."""
    return {tag for s in secs if s.general for tag in tagged(s.clause(f"Default {word.lower()}"))}


def cites_fetch(text):
    """Whether a text gives a value from a call of an outbound.md."""
    return any("outbound" in map(kind_of, p.split("/")) for p in PATH.findall(text))


def fetches(sec):
    """Whether a call of an api.md has a fetch under With:."""
    return any(cites_fetch(t) for t, _ in sec.clause("With"))


def check_default_failure(index, all_secs, calls):
    """Default failure: holds one outcome, and one per failure or refusal
    of the calls of its documents: its own, and for one of the root, every
    one it gives its defaults to."""
    uis = {document: secs for (document, kind), secs in all_secs.items() if kind == "ui"}
    for document, secs in uis.items():
        tags = default_tags(secs, "Failure")
        if len(tags) < 2:
            continue
        told = {tag for d, others in uis.items() if document in (d, index.shared_by(d))
                for s in others for e in s.events for it in items(e.clause("Does"))
                for path in CALLS.findall(it.text) if path in calls for tag in calls[path].told}
        if len(tags - told) != 1:
            sec = next(s for s in secs if s.general and s.has("Default failure"))
            report("interfaces", sec.origin, f"{sec.path}: Default failure: holds one outcome, and may hold "
                   "others, each with the tag of the Failure: or of an Invalid:, in api.md, of a call of its documents")


def check_replaces(sec, word, default):
    """A clause that replaces a default, or one outcome of it, says
    something else: than the one of its tag, or else than any."""
    for tag, texts in contents(items(sec.clause(word))).items():
        if texts and texts in ([default[tag]] if tag in default else default.values()):
            origin = next(o for w, o, _ in sec.clauses if w == word)
            report("interfaces", origin, f"{sec.path}: {word}: is the same as its default")


def answers(name, origin, present, own, ran, general_tags):
    """The lines of runs: one per case of each operation, unless a
    default answers its tag; no other tag. A line may replace the default
    by another answer. present maps a tag to
    its origin, own and general_tags to its contents; name(tag) names it
    in a message."""
    allowed = set()
    for op in ran:
        allowed |= {slug(c.tag) for c in op.cases}
        for case in op.cases:
            tag = slug(case.tag)
            if tag in general_tags:
                if tag in present and own[tag] == general_tags[tag]:
                    report("interfaces", present[tag], f"{name(tag)}: the default already gives "
                           f"this answer to this case of {op.path}")
            elif tag not in present:
                report("interfaces", origin, f"{name(tag)} is missing: each case of {op.path} has its line")
    names = ", ".join(op.path for op in ran)
    for tag, at in present.items():
        if tag not in allowed:
            report("interfaces", at, f"{name(tag)} is no case of {names}")


# The condition of an item of an event: `closes if ./title is empty`
ITEM_CONDITION = re.compile(r",?\s+(?:if\s.*|otherwise)$", re.DOTALL)
RAISES = re.compile(r"\b[Rr]aises\s+([^\W_][\w-]*)\s+with\s+(.*)$")


def raised(secs):
    """`component <name>` or `dialog <name>` -> {event: the values it
    raises}."""
    out = {}
    for sec in secs:
        if sec.name and sec.name.startswith(("Component ", "Dialog ")):
            comp = out.setdefault(" ".join(sec.name.split()).lower(), {})
            for it in (it for e in sec.events for _, _, body in e.clauses for it in items(body)):
                m = RAISES.search(it.text)
                if m:
                    comp.setdefault(tag_slug(m.group(1)), set()).update(
                        c.rsplit("/", 1)[-1] for c in RELATIVE.findall(ITEM_CONDITION.sub("", m.group(2))))
    return out


class ApiCall:
    """A call of an api.md: its section, the operation it runs, the
    inputs it gives itself, by Default inputs: or With:, the tags of its
    Failure:, its own or default_failures, when it fetches, these and the
    tags of its refusals, the shared ones included, and whether only the
    parts of the software make it, without Call: nor Trigger:."""
    def __init__(self, sec, document, given, default_failures, shared_refusals):
        self.sec, self.document = sec, document
        self.runs = next((p for t, _ in sec.clause("Runs") for p in PATH.findall(t)), None)
        self.given = given | {slug(m.group(1)) for it in items(sec.clause("With"))
                              if it.indent == 0 and (m := NAMED_INPUT.match(it.text))}
        self.failures = (set(tagged(sec.clause("Failure"))) or default_failures) if fetches(sec) else set()
        self.told = self.failures | set(tagged(sec.clause("Invalid"))) | shared_refusals
        self.internal = not (sec.has("Call") or sec.has("Trigger"))


def api_calls(index, all_secs):
    """The calls of every api.md that run an operation, by path."""
    return {sec.path: call for (document, kind), secs in all_secs.items() if kind == "api"
            for given in [general_of(secs)[1]]
            for failures in [default_tags(secs, "Failure")
                             or default_tags(all_secs.get((index.shared_by(document), kind), []), "Failure")]
            for refusals in [{tag for s in [*secs, *all_secs.get((index.shared_by(document), kind), [])] if s.general
                              for tag in tagged(s.clause("Invalid"))}]
            for sec in secs if not sec.general
            for call in [ApiCall(sec, document, given, failures, refusals)] if call.runs}


class Border:
    """What an interface may run and call: the operations of its own
    part, and the calls of the others."""
    def __init__(self, document, parts, ops, homes, calls):
        self.document, self.parts = document, parts   # parts: document -> its part
        self.ops, self.homes, self.calls = ops, homes, calls

    def far(self, path):
        """The parts of an operation that is not on the part of the interface, else None."""
        own, home = self.parts.get(self.document), self.homes.get(path)
        return home if own and home and own not in home else None

    def check_run(self, name, path, origin):
        if self.far(path):
            report("interfaces", origin, f"{name}: {path} is on {', '.join(sorted(self.far(path)))}: an interface "
                   "runs the operations of its own part, and calls the api.md of another")

    def called(self, name, path, origin):
        """The call at path, of another part, or None once reported."""
        call = self.calls.get(path)
        if not call:
            report("interfaces", origin, f"{name}: {path} is no call of an api.md that runs an operation")
        elif self.parts.get(self.document) == self.parts.get(call.document):
            report("interfaces", origin, f"{name}: {path} is a call of its own part: it runs {call.runs}")
        return call

    def cases(self, path):
        """The operation whose cases answer a run or a call, or None."""
        return self.ops.get(self.calls[path].runs if path in self.calls else path)


BOUND = re.compile(r"`([\w-]+)`\s+from\b")
ELEMENT = re.compile(r"\./([a-z0-9][a-z0-9-]*)")
OUTCOME = re.compile(r"^(?:\./[a-z0-9-]+/[a-z0-9-]+|/\S+)$")
EVENT_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# A trigger naming a call or an operation: `/tasks/api/add: added`
NAMED_OPERATION = re.compile(r"^(/\S+):\s+(.+)$")
ANY_ANSWER = "any answer or none"
# A trigger from another part, by the path of its send.
MESSAGE = re.compile(r"^message\s+(/\S+)$")


def check_ui_section(sec, border, general_tags, general_inputs, raises, default_failure, sends, fetched):
    """default_failure: the outcomes of the default, by tag; sends:
    the paths of the sends of outbound.md; fetched: the inputs that
    Default inputs: takes from a fetch."""
    if not UI_KIND.match(sec.name):
        report("interfaces", sec.origin, f'section "{sec.name}" is Page <name>, Dialog <name> '
               "or Component <name>")
    if sec.name.startswith("Page ") and not sec.has("Route"):
        report("interfaces", sec.origin, f"{sec.path}: a page starts with Route:")
    if sec.has("Route") and not sec.name.startswith("Page "):
        report("interfaces", sec.origin, f"{sec.path}: Route: is only in a page")
    if sec.has("Given") and sec.name.startswith("Page "):
        report("interfaces", sec.origin, f"{sec.path}: Given: is only in a dialog or a component")
    view = items(sec.clause("View"))
    elements = {tag_slug(it.raw): it.text for it in view if it.numbered and it.raw}
    dialogs = {t for t, text in elements.items() if text.startswith("Dialog ")}
    sources = set(elements)
    for it in items(sec.clause("Given")):
        sources |= {slug(n) for n in GIVEN_INPUT.findall(it.text)}
    for it in items(sec.clause("Route")):
        sources |= {slug(n) for n in ROUTE_VALUE.findall(it.text)}
    holding = {}       # element -> the dialog or component it holds
    for t, text in elements.items():
        if text.startswith(("Component ", "Dialog ")):
            name = " ".join(text.split()).lower()
            known = [c for c in raises if name.startswith(c)]
            if known:
                holding[t] = max(known, key=len)
    for event in sec.events:
        check_ui_event(sec, event, border, general_tags, sources | general_inputs, elements, dialogs, holding,
                       raises, default_failure, sends, fetched)
    for it in items(sec.lines):
        text = QUOTED.sub("", INLINE_CODE.sub("", it.text))
        for raw in CITED_TAG.findall(text):
            report("interfaces", it.origin, f"[{raw}]: brackets only define a tag; cite it by its path")


def check_ui_event(sec, event, border, general_tags, sources, elements, dialogs, holding, raises,
                   default_failure, sends, fetched):
    """An event: On:, its triggers; Does:, what it does; the outcomes of
    its call or its run under Invalid:, Outcomes: and Failure:."""
    name = event.path
    if not EVENT_NAME.fullmatch(event.name):
        report("interfaces", event.origin, f"{name}: the heading of an event is the last segment of its path, "
               "e.g. save-click")
    for word in ("On", "Does"):
        if not event.has(word):
            report("interfaces", event.origin, f"{name}: an event has On:, its triggers, then Does:")
            return
    does = [b for b in items(event.clause("Does")) if b.indent is not None]
    clauses = {c: [b for b in items(event.clause(c)) if b.indent is not None]
               for c in OUTCOME_CLAUSES if event.has(c)}   # clause -> its outcomes
    listed, followed = set(), []   # the values raised; (call or operation, origin) of the triggers
    for it in items(event.clause("On")):
        t = it.text.rstrip(";.").strip()
        m = NAMED_OPERATION.match(t)
        op = m and border.cases(m.group(1))
        if op:
            followed.append((m.group(1), it.origin))
            if m.group(1) in border.calls:
                border.called(name, m.group(1), it.origin)
            elif border.far(m.group(1)):
                report("interfaces", it.origin, f"{name}: {m.group(1)} is on another part: a trigger gives the "
                       "call of its api.md")
            tags = {slug(c.tag) for c in op.cases}
            for tag in [] if m.group(2) == ANY_ANSWER else re.split(r"\s*,\s*", m.group(2)):
                if tag not in tags:
                    report("interfaces", it.origin, f"{name}: {tag} is no case of {op.path}; a trigger gives "
                           f"cases of the operation, or `{ANY_ANSWER}`")
            continue
        if m or t in border.ops or t in border.calls:
            report("interfaces", it.origin, f'{name}: trigger "{t}" is not `<call or operation>: <case>, <case>` or '
                   f"`<call or operation>: {ANY_ANSWER}`")
            continue
        m = MESSAGE.match(t)
        if m:
            if m.group(1) not in sends:
                report("interfaces", it.origin, f"{name}: {m.group(1)} is no send of an outbound.md")
            continue
        if t in ("arrival", "start") or t.startswith("every ") or OUTCOME.match(t):
            continue
        e = ELEMENT.search(t)
        if not e:
            if t.startswith("close of "):
                report("interfaces", it.origin, f'{name}: trigger "{t}" is not `close of ./<dialog>`')
            continue    # in plain words: left to the agents
        el = e.group(1)
        if el not in elements:
            report("interfaces", it.origin, f"{name}: ./{el} is no element of {sec.path}")
        elif t.startswith("close of ") and el not in dialogs:
            report("interfaces", it.origin, f"{name}: ./{el} is no dialog of {sec.path}")
        if " from " in t:
            listed |= raises.get(holding.get(el), {}).get(tag_slug(t.split()[0]), set())
    run = None
    for b in does:
        for r in [*RUN.finditer(b.text), *CALLS.finditer(b.text)]:
            if run:
                report("interfaces", b.origin, f"{name}: an event makes at most one call or run; a "
                       "follow-up makes the next")
            run = r.group(1)
            listed |= {slug(x) for x in BOUND.findall(b.text)}
            if r.re is RUN:
                border.check_run(name, run, b.origin)
            else:
                border.called(name, run, b.origin)
        check_closes(name, sec, b, dialogs)
    if sec.name.startswith("Page "):
        for it in (it for _, _, body in event.clauses for it in items(body) if RAISE.match(it.text)):
            report("interfaces", it.origin, f"{name}: `raises` is only in a dialog or a component")
    for path, origin in followed:
        if path == run:
            report("interfaces", origin, f"{name}: {path} triggers it, and it makes it: each answer would send "
                   "it again")
    present = {}       # clause -> {tag: origin}
    conditions = {}    # tag of Invalid: -> what follows it on its line
    for c, outs in clauses.items():
        level, present[c], groups = None, {}, []
        for b in outs:
            level = b.indent if level is None else level
            if b.indent == level and b.raw:
                for r, _ in b.tags:
                    present[c][tag_slug(r)] = b.origin
                    if c == "Invalid":
                        conditions[tag_slug(r)] = b.text
                groups.append((b, []))
            elif b.indent > level:
                if RUN.search(b.text) or CALLS.search(b.text):
                    report("interfaces", b.origin, f"{name}: an outcome calls and runs nothing: a follow-up does")
                if groups:
                    groups[-1][1].append(b)
                check_closes(name, sec, b, dialogs)
        for head, kids in groups:
            nothing = [k for k in kids if k.text.startswith("nothing:")]
            if nothing and (len(kids) > 1 or not all(untested for _, untested in head.tags)):
                report("interfaces", nothing[0].origin, f"{name}: nothing: is the one item of an "
                       "outcome that cannot happen, tagged [!<case>]")
    at_clause = {w: o for w, o, _ in event.clauses}
    if clauses and not run:
        word = next(iter(clauses))
        report("interfaces", at_clause[word], f"{name}: {word}: follows an event that calls or runs something")
    check_numbered(name, event)
    call = border.calls.get(run)
    op = border.cases(run)
    if (run and not call and op and "Failure" in clauses and not any(cites_fetch(b.text) for b in does)
            and not fetched & {slug(n) for n in op.inputs}):
        report("interfaces", at_clause["Failure"], f"{name}: Failure: is for a call, or a run with a fetch")
    lost = set(present.get("Failure", {}))
    if len(lost) > 1 and len(lost - (call.told if call else set())) != 1:
        report("interfaces", at_clause["Failure"], f"{name}: Failure: holds one outcome, and may hold "
               "others, each with the tag of an Invalid: of the call in api.md, or of its Failure: there when it fetches")
    if call and not default_failure and "Failure" not in present:
        report("interfaces", event.origin, f"{name}: a call has Failure:, its own or a default")
    if call and call.failures:
        own = contents(clauses.get("Failure", []))
        # the general outcome of the event replaces the one of the default
        said = {t: texts for t, texts in default_failure.items()
                if t in call.told or not own.keys() - call.told}
        said.update(own)
        never = {t for t, texts in said.items() if any(x.startswith("nothing:") for x in texts)}
        if never and not (said.keys() - never) & call.failures:
            report("interfaces", event.origin, f"{name}: Failure: cannot happen, but the fetch of {run} may fail: "
                   f"an outcome [{', '.join(sorted(call.failures))}] says what is shown then")
    if not op:
        return
    given = call.given if call else set()
    for tag, at in present.get("Invalid", {}).items():
        if tag in {slug(n) for n in op.inputs}:
            if conditions[tag]:
                report("interfaces", at, f"{name}/{tag}: the tag of an input stands for a value not of "
                       "its type; a condition has a tag of its own")
        elif not CONDITION.match(conditions[tag]):
            report("interfaces", at, f"{name}/{tag}: an outcome of Invalid: is tagged with an input "
                   f"of {run}, or says When <condition>:")
    answers(lambda tag: f"{name}/{tag}", event.origin, present.get("Outcomes", {}),
            contents(clauses.get("Outcomes", [])), [op], general_tags)
    for n in op.inputs:
        if slug(n) not in sources | listed | given:
            report("interfaces", event.origin, f"{name}: input {n} of {run} has no source: an element, "
                   "a given value, a value of the route, a raised value, Default inputs: or with"
                   + (", nor does the call give it" if call else ""))


RAISE = re.compile(r"^[Rr]aises\s")


def check_numbered(name, sec):
    """Several items of Invalid: are numbered: they are read in order."""
    top = [it for it in items(sec.clause("Invalid")) if it.indent == 0]
    if len(top) > 1 and not all(it.numbered for it in top):
        report("interfaces", top[0].origin, f"{name}: Invalid: several items are numbered")


CLOSES = re.compile(r"^closes\b(.*)$")


def check_closes(name, sec, b, dialogs):
    """closes, or closes the dialog, in a dialog: it closes itself;
    closes ./<dialog>, in its holder."""
    m = CLOSES.match(ITEM_CONDITION.sub("", b.text))
    if not m:
        return
    e = ELEMENT.search(m.group(1))
    if e:
        if e.group(1) not in dialogs:
            report("interfaces", b.origin, f"{name}: ./{e.group(1)} is no dialog of {sec.path}")
    elif not sec.name.startswith("Dialog "):
        report("interfaces", b.origin, f"{name}: closes alone is in a dialog, closing it; its "
               "holder says closes ./<dialog>")


def tagged(lines):
    """The tags of the top items of a clause, each with its origin."""
    return {tag_slug(r): it.origin for it in items(lines) if it.indent == 0 for r, _ in it.tags}


def check_refusals(sec):
    """The items of Invalid: and of Failure:, or its default, of a section
    of api.md, the anonymous one included."""
    check_numbered(sec.path, sec)
    for it in items(sec.clause("Invalid")):
        if it.indent == 0 and not (it.raw and CONDITION_ANSWER.match(it.text)):
            report("interfaces", it.origin, f"{sec.path}: an item of Invalid: is tagged, and says "
                   "When <condition>: <answer>")
    for word in ("Failure", "Default failure"):
        if sec.has(word) and len(tagged(sec.clause(word))) != 1:
            report("interfaces", sec.origin, f"{sec.path}: {word}: holds one tagged item")


def check_api_section(sec, border, general_tags, default_failure, several):
    """default_failure: whether the calls have a default; several:
    whether the software has several parts, which may call each other."""
    internal = several and sec.has("Runs") and not (sec.has("Call") or sec.has("Trigger"))
    if internal and sec.has("Answers"):
        report("interfaces", sec.origin, f"{sec.path}: a call without Call: nor Trigger:, which only the parts "
               "make, has no Answers:")
    if not (internal or sec.has("Call") or sec.has("Trigger")):
        report("interfaces", sec.origin, f"{sec.path}: a call starts with Call:, or Trigger: for a call "
               "by the system")
    if fetches(sec) and not (sec.has("Failure") or default_failure):
        report("interfaces", sec.origin, f"{sec.path}: a call that fetches has Failure:, its own or "
               "a default")
    runs = [p for t, _ in sec.clause("Runs") for p in PATH.findall(t)]
    if not runs:
        # a static file: nothing chooses between several answers
        if (any(sec.has(c) for c in ("Trigger", "Runs", "With", "Invalid", "Failure"))
                or len(tagged(sec.clause("Answers"))) != 1):
            report("interfaces", sec.origin, f"{sec.path}: a call has Runs:, the operation it runs, or "
                   "is a static file, with only Call: and one answer")
        return
    for it in items(sec.clause("Trigger")):
        if it.indent == 0 and not it.raw:
            report("interfaces", it.origin, f"{sec.path}: the trigger of a call by the system is tagged")
    border.check_run(sec.path, runs[0], sec.origin)
    for it in items(sec.clause("With")) if runs[0] in border.ops else []:
        m = NAMED_INPUT.match(it.text) if it.indent == 0 else None
        if m and slug(m.group(1)) not in map(slug, border.ops[runs[0]].inputs):
            report("interfaces", it.origin, f"{sec.path}: With: gives {m.group(1)}, no input of {runs[0]}")
    if runs[0] not in border.ops or internal:
        return
    answers(lambda tag: f"{sec.path}/{tag}", sec.origin, tagged(sec.clause("Answers")),
            contents(items(sec.clause("Answers"))), [border.ops[runs[0]]], general_tags)


# The outcome of an answer of a fetch, at its place: `<answer>: yields <value>, cached 1 h.`
FETCHED = re.compile(r":\s+(?:yields\s|fails(?:\.|,|$))|,\s+cached\s[^,]*$")


def check_send_clauses(sec, default_failure):
    """Failure: and Delivery:, and their defaults, hold one item; a send
    has a Failure:, its own or a default. A section without After: is a
    fetch, which has its own."""
    for word in ("Failure", "Delivery", "Default failure", "Default delivery"):
        if sec.has(word) and len(tagged(sec.clause(word))) != 1:
            report("interfaces", sec.origin, f"{sec.path}: {word}: holds one tagged item")
    for word in ("Answers", "Failure", "Default failure") if sec.general or sec.has("After") else ():
        for it in items(sec.clause(word)):
            if FETCHED.search(QUOTED.sub("", INLINE_CODE.sub("", it.text))):
                report("interfaces", it.origin, f"{sec.path}: {word}: yields, fails and cached are only in a fetch")
    if sec.general:
        return
    if not sec.has("After"):
        for word in ("For each", "Delivery"):
            if sec.has(word):
                report("interfaces", sec.origin, f"{sec.path}: {word}: is in a send, which has After:")
        if not sec.has("Answers"):
            report("interfaces", sec.origin, f"{sec.path}: a fetch has Answers:")
    if not sec.has("Failure") and not (sec.has("After") and default_failure):
        report("interfaces", sec.origin, f"{sec.path}: a call has Failure:, its one tagged item")


# An input a call to another part is given: "`order` from `order.id`", or "`product`"
BINDING = re.compile(r"`([\w-]+)`(?:\s+from\s+(?:`[^`]*`|[^,`])+)?")


def check_outbound_section(sec, border):
    """A send follows cases of operations; no call runs an operation; a
    call has its request, which may call another part."""
    ops = border.ops
    for it in items(sec.lines):
        if RUN.search(it.text):
            report("interfaces", it.origin, f"{sec.path}: outbound.md runs no operation: an answer "
                   "that changes the state triggers a call by the system in api.md")
    for t, origin in sec.clause("After"):
        for path in PATH.findall(t)[:1]:
            op, _, tag = path.rpartition("/")
            if op not in ops or tag not in {slug(c.tag) for c in ops[op].cases}:
                report("interfaces", origin, f"{sec.path}: After: cites {path}, no case of an operation")
    if not tagged(sec.clause("Request")):
        report("interfaces", sec.origin, f"{sec.path}: a call has Request:, its one tagged item")
    for it in items(sec.clause("Request")):
        m = CALLS.match(it.text)
        call = m and border.called(sec.path, m.group(1), it.origin)
        if not call or call.runs not in ops:
            continue
        bound = {slug(n) for n in BINDING.findall(it.text[m.end():])}
        for n in ops[call.runs].inputs:
            if slug(n) not in bound | call.given:
                report("interfaces", it.origin, f"{sec.path}: input {n} of {m.group(1)} is given neither by the "
                       "request nor by the call")
        answers(lambda tag: f"{sec.path}/{tag}", sec.origin, tagged(sec.clause("Answers")), {}, [ops[call.runs]], {})


def check_interfaces(index):
    """The sections of ui.md, api.md and outbound.md, and the lines
    answering each case of the operations they run."""
    ops = parse_operations(index.tree)
    all_secs = interface_sections(index.tree)
    calls, homes, several = api_calls(index, all_secs), operation_homes(index, ops), bool(software_parts(index))
    parts = {document: found[0][0] for document, found in index.parts.items() if found}
    sends = {s.path for (_, kind), secs in all_secs.items() if kind == "outbound" for s in secs if s.has("After")}
    for (document, kind), secs in all_secs.items():
        general_tags, general_inputs = general_of(secs)
        # the defaults of the root, unless the document gives its own; not its inputs
        shared = all_secs.get((index.shared_by(document), kind), [])
        general_tags = {**general_of(shared)[0], **general_tags}
        raises = raised(secs) if kind == "ui" else {}
        defaults = {word: {**default_contents(shared, word), **default_contents(secs, word)} if (kind, word) == ("ui", "Failure")
                    else default_contents(secs, word) or default_contents(shared, word)
                    for word in ("Failure", "Delivery")}
        border = Border(document, parts, ops, homes, calls)
        fetched = {slug(m.group(1)) for s in secs if s.general for it in items(s.clause("Default inputs"))
                   if cites_fetch(it.text) and (m := NAMED_INPUT.match(it.text))}
        for sec in secs:
            if kind == "api":
                check_refusals(sec)
            elif kind == "outbound":
                check_send_clauses(sec, bool(defaults["Failure"]))
            else:
                for it in items(sec.clause("Rules")):
                    if it.indent == 0 and not it.raw:
                        report("interfaces", it.origin, f"{sec.path}: a rule of Rules: is tagged")
            if sec.general:
                continue
            for word, default in defaults.items():
                # a fetch has its own Failure:, whatever the default of the sends
                for s in [sec, *sec.events] if kind != "outbound" or sec.has("After") else []:
                    check_replaces(s, word, default)
            if kind == "ui":
                check_ui_section(sec, border, general_tags, general_inputs, raises, defaults["Failure"], sends,
                                 fetched)
            elif kind == "api":
                check_api_section(sec, border, general_tags, bool(defaults["Failure"]), several)
            else:
                check_outbound_section(sec, border)
    uis = [s for (_, kind), secs in all_secs.items() if kind == "ui" for s in secs]
    check_holders([s for s in uis if not s.general])
    check_routes(uis)
    check_default_failure(index, all_secs, calls)
    refined = {own: path for _, path, own, _ in index.refines}
    for c, origin, rel in index.cites:
        if doc_parts(rel)[1] not in INTERFACES:
            continue
        for own, path in refined.items():
            if c == own or c.startswith(own + "/"):
                report("interfaces", origin, f"{c}: a refinement runs by the path "
                       f"it refines, {path}{c[len(own):]}")


def check_holders(secs):
    """A dialog or a component never cites an element of a section
    holding it: it gets values through Given:."""
    elements = {s.path: {tag_slug(it.raw) for it in items(s.clause("View")) if it.numbered and it.raw}
                for s in secs}
    held = {" ".join(s.name.split()).lower(): s.path for s in secs
            if s.name.startswith(("Dialog ", "Component "))}
    holders = {}       # held section -> the sections holding it
    for s in secs:
        for it in items(s.clause("View")):
            text = " ".join(it.text.split()).lower()
            known = [n for n in held if it.numbered and text.startswith(n)]
            if known:
                holders.setdefault(held[max(known, key=len)], set()).add(s.path)
    for s in secs:
        for holder in sorted(holders.get(s.path, ())):
            for text, origin in s.lines:
                for c in CITE.findall(INLINE_CODE.sub("", text)):
                    if c.startswith(holder + "/") and c[len(holder) + 1:] in elements[holder]:
                        report("interfaces", origin, f"{s.path}: {c} is an element of {holder}, which "
                               "holds it: a held section gets values through Given:")


def check_contents(index):
    """The sections of contents.md: each text with its Goal:, untagged,
    cited by another document."""
    cited = {c for c, _, rel in index.cites if doc_parts(rel)[1] != "contents"}
    for secs in interface_sections(index.tree, {"contents"}).values():
        for sec in secs:
            for text, origin in sec.lines:
                m = TAG.match(text)
                if m:
                    report("contents", origin, f"[{m.group(2)}]: contents.md has no tags")
            if sec.general:
                continue
            if not sec.has("Goal"):
                report("contents", sec.origin, f"{sec.path}: a text has Goal:")
            if sec.path not in cited:
                report("contents", sec.origin, f"{sec.path}: no document cites this text")


def check_scenarios(index):
    """Each scenario: `Plays:` in an abuse scenario only, `Start:`, then
    `Steps:`, a numbered list; no tags. Each path under `Plays:` is a
    threat with `Mitigated:`, tagged without `!`."""
    for rel, lines in sorted(index.tree.items()):
        if doc_parts(rel)[1] != "scenarios" or section_file(rel) == "map":
            continue
        for sec in doc_sections(rel, lines):
            for text, origin in sec.lines:
                m = TAG.match(text)
                if m:
                    report("scenarios", origin, f"[{m.group(2)}]: a scenario has no tags")
            if sec.general:
                continue
            if not sec.has("Steps"):
                report("scenarios", sec.origin, f"{sec.name}: a scenario has Steps:")
            for text, origin in sec.clause("Steps"):
                if re.match(r"^[-*]\s", text):
                    report("scenarios", origin, f"{sec.name}: the steps are a numbered list")
                    break
    threats = {path: untested for path, _, _, stem, untested in index.tags if stem == "security"}
    accepted = {f"{sec.path}/{name}" for rel, lines in index.tree.items()
                if doc_parts(rel)[1] == "security" and section_file(rel) != "map"
                for sec in doc_sections(rel, lines)
                for name, _, rulings, _ in threat_rulings(sec) if rulings == ["Accepted"]}
    for scenario, path, origin in index.plays:
        if path not in index.targets:
            continue
        if path not in threats:
            report("scenarios", origin, f"{path}: Plays: cites a threat")
            continue
        if threats[path]:
            report("scenarios", origin, f"{path}: a threat a scenario plays has a test; drop the ! of its tag")
        if path in accepted:
            report("scenarios", origin, f"{path}: a threat a scenario plays has Mitigated:; nothing stops this one")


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
    """The documents every project has, each listed by the README.md of
    its domain, and each file of a folder of one kind by its map; several
    interfaces of a kind, in a domain, each with a name of its own."""
    if not index.tree:
        return
    documents = {document_of(rel): lines[0][1] if lines else (rel, 1) for rel, lines in sorted(index.tree.items())}
    for path, where in (("/security", "at the top level"), (index.technical, f"in {index.root}/" if index.root else "at the top level")):
        if path not in documents:
            report("documents", (DOCS.as_posix(), 0), f"no {path.rsplit('/', 1)[-1]}.md {where}")
    for document, origin in documents.items():
        kind = document.rsplit("/", 1)[-1]
        named = sorted(d for d in documents if d.startswith(document + "-") and "/" not in d[len(document):])
        if kind in INTERFACES and named:
            report("documents", origin, f"{document} and {named[0]}: with several interfaces of a kind, "
                   f"each has a name of its own, {kind}-<name>.md")
    indexed, mapped = {}, {}   # domain, or folder of one kind -> what its README.md lists
    for rel in sorted(index.tree):
        domain, kind, _ = doc_parts(rel)
        if kind not in CLAUSES or kind == "readme":   # a document the form does not list is not checked
            continue
        parts, k = document_parts(rel)
        folder = "/".join(parts[:k + 1]) if k < len(parts) - 1 else None
        indexed.setdefault(domain, {})[parts[k] + ("/" if folder else ".md")] = True
        if folder and kind != "design" and section_file(rel) != "map":
            mapped.setdefault(folder, []).append(rel.rsplit("/", 1)[-1])
    for domain, names in indexed.items():
        check_listed(index, domain, "Documents", names)
    for folder, names in mapped.items():
        check_listed(index, folder, "Sections", names)


LINK = re.compile(r"\]\(([^)#\s]+)")


def check_listed(index, folder, word, names):
    """The README.md of a folder, a domain or one of one kind, lists each
    name, a file or a folder ending with /, by a link under word."""
    rel = next((r for r in index.tree if r.lower() == f"{folder}/readme.md".lstrip("/").lower()), None)
    if rel is None:
        where = f"{DOCS.as_posix()}/{folder}".rstrip("/")
        report("documents", (where, 0), f"no README.md, whose {word}: lists {', '.join(names)}")
        return
    lines = index.tree[rel]
    links = [posixpath.normpath(target) for text, _ in anonymous(rel, lines).clause(word) for target in LINK.findall(text)]
    missing = [name for name in names
               if not any(link.split("/")[0] + "/" == name if name.endswith("/") else link == name for link in links)]
    if missing:
        report("documents", lines[0][1] if lines else (rel, 1), f"{word}: does not list {', '.join(missing)}")


def check_mockups(root, index):
    """Each mockup, an .html file of `_design/` or of its folder of one
    of several UIs, has the name of a section of the ui.md next to it;
    the README.md of the domain lists the folder."""
    sections = {path for _, kind, _, _, _, path in index.sections if kind == "ui"}
    folders = set()
    for p in sorted(root.rglob("*.html")) if root.is_dir() else []:
        parts = p.relative_to(root).parts
        if "_design" not in parts[:-1]:
            continue
        k = parts.index("_design")
        folders.add("/".join(parts[:k]))
        inner = parts[k + 1:-1]
        if len(inner) > 1 or inner and kind_of(inner[0].lower()) != "ui":
            continue   # a file the mockups share
        ui = "/".join(("", *parts[:k], *(inner or ("ui",)))).lower()
        if f"{ui}/{p.stem.lower()}" not in sections:
            report("documents", (p.as_posix(), 0), f"a mockup has the name of a section of {ui}, e.g. page-board.html")
    for domain in sorted(folders):
        if f"{domain}/_design/general.md".lstrip("/") not in index.tree:   # else check_documents does
            check_listed(index, domain, "Documents", ["_design/"])


CHECKS = ("Full", "Impacted", "Release")
CHECK_ITEM = re.compile(r"^[-*]\s+([^:`]+):")


def anonymous(rel, lines):
    return doc_sections(rel, lines)[0]


def software_parts(index):
    """The parts of the software: path -> section, the `##` of the
    technical.md of the root."""
    return {s.path: s for (document, _), secs in interface_sections(index.tree, {"technical"}).items()
            if document == index.technical for s in secs if not s.general}


def check_technical(index):
    """Each technical.md: its tags, and in the root its clauses and
    the parts; any other has only its conventions."""
    parts = software_parts(index)
    for (document, _), secs in interface_sections(index.tree, {"technical"}).items():
        for sec in secs:
            citable = {o for word in ("Stack", "Channels", "Conventions", STATEMENTS) for _, o in sec.clause(word)}
            for text, origin in sec.lines:
                m = TAG.match(text)
                if m and not m.group(1):
                    report("technical", origin, f"[{m.group(2)}]: a tag of technical.md starts with !")
                elif m and origin not in citable:
                    report("technical", origin, f"[!{m.group(2)}]: a tag is under Conventions:, a rule of the "
                           "code, Stack: or Channels:, a fact of the environment, or Statements:")
        if document != index.technical:
            for sec in secs:
                if not sec.general:
                    report("technical", sec.origin, f"{sec.path}: a part is in the technical.md of {index.root}")
                    continue
                for word, origin, _ in sec.clauses:
                    if word not in ("Conventions", STATEMENTS):
                        report("technical", origin, f"{document}: {word}: is in the technical.md of {index.root}; "
                               "any other has only Conventions: and Statements:")
            continue
        general = next((s for s in secs if s.general), None)
        lines = index.tree[(general or secs[0]).rel]
        origin = lines[0][1] if lines else (secs[0].rel, 1)

        def has(word):
            return general is not None and general.has(word)

        for need in ("Test levels", "Test budget", "Checks"):
            if not has(need):
                report("technical", origin, f"{document} has no {need}:")
        if not has("Stack") and not (parts and all(s.has("Stack") for s in parts.values())):
            report("technical", origin, f"{document} has no Stack:, in the anonymous section or in every part")
        seen = set()
        for text, o in clause_items(general.clause("Checks")) if has("Checks") else []:
            m = CHECK_ITEM.match(text)
            name = m and m.group(1)
            if name not in CHECKS:
                report("technical", o, f"{document}: an item of Checks: is {', '.join(c + ':' for c in CHECKS)}")
            elif name in seen:
                report("technical", o, f"{document}: Checks: has {name}: twice")
            seen.add(name)
        if has("Checks") and "Full" not in seen:
            report("technical", origin, f"{document}: Checks: has no Full: item")
        for text, o in clause_items(general.clause("Channels")) if general else []:
            if not TAG.match(text):
                report("technical", o, f"{document}: an item of Channels: has a tag")
        if len(parts) == 1 and not has("Channels"):
            report("technical", origin, f"{document}: software in one part has no section for it, unless its "
                   "instances exchange messages, over Channels:")
        for need in ("Architecture", "Channels") if len(parts) > 1 or parts and has("Channels") else ():
            if not has(need):
                report("technical", origin, f"{document} has no {need}:, with several parts")
    check_parts(index, parts)


def check_parts(index, parts):
    """With parts: each has its description and its instances, and each
    interface is of one, but one of the root that holds only defaults.
    Without, nothing names one."""
    for path, sec in parts.items():
        if not sec.prose:
            report("technical", sec.origin, f"{path}: a part has a description, the data it carries")
        if len(clause_items(sec.clause("Instances"))) != 1:
            report("technical", sec.origin, f"{path}: a part has Instances:, one item: one, or one per what")
    for (document, kind), secs in interface_sections(index.tree, INTERFACES | {"model", "operations",
                                                                               "migrations"}).items():
        cited = [item for s in secs for word in ("Part", "Default part") for item in part_items(s, word)]
        for path, origin in cited:
            if not parts:
                report("technical", origin, f"{document}: Part: is for software in several parts")
            elif path in index.targets and path not in parts:
                report("technical", origin, f"{path} is no part of technical.md")
        only_defaults = index.shared_by(document) is None and all(s.general for s in secs)
        if parts and kind in INTERFACES and len(cited) != 1 and (cited or not only_defaults):
            report("technical", secs[0].origin, f"{document}: an interface has Part:, its one part")


# A nested path item of a ruling: `    - /accounts/operations/member-request/not-member`
PATH_ITEM = re.compile(r"^\s+[-*]\s+(/\S+?)\.?\s*$")


# An asset, an actor or an item of trust: `- Admin: runs the server.`
NAMED_ITEM = re.compile(r"^[-*]\s+([^:`]+?):\s+\S")
RULING = re.compile(r"^\s+[-*]\s+(Mitigated|Accepted):")


def threat_rulings(sec):
    """The threats of a boundary: [tag or None, origin, its rulings,
    whether Mitigated: has a path]."""
    threats = []
    for text, origin in sec.clause("Threats"):
        if TOP_ITEM.match(text):
            m = TAG.match(text)
            threats.append([m and m.group(2), origin, [], False])
        elif threats:
            m = RULING.match(text)
            if m:
                threats[-1][2].append(m.group(1))
            elif PATH_ITEM.match(text) and threats[-1][2][-1:] == ["Mitigated"]:
                threats[-1][3] = True
    return threats


def check_rulings(sec):
    """Each threat is tagged and ruled: Mitigated:, with a path, then
    Accepted:, or one of them."""
    for tag, origin, rulings, path in threat_rulings(sec):
        name = f"[{tag}]" if tag else "a threat"
        if not tag:
            report("security", origin, "Threats: a threat has a tag")
        if rulings not in (["Mitigated"], ["Accepted"], ["Mitigated", "Accepted"]):
            report("security", origin, f"{name}: a threat has Mitigated:, Accepted:, or both in this order")
        elif rulings[0] == "Mitigated" and not path:
            report("security", origin, f"{name}: Mitigated: cites the statements that mitigate it")


def check_no_asset(index):
    """With the asset None, a security.md has nothing else."""
    for (document, _), secs in interface_sections(index.tree, {"security"}).items():
        named = [(m.group(1).lower(), origin) for s in secs for text, origin in clause_items(s.clause("Assets"))
                 if (m := NAMED_ITEM.match(text))]
        none = next((origin for name, origin in named if name == "none"), None)
        if none and (len(named) > 1 or any(not s.general or s.has("Actors") or s.has("Trust") for s in secs)):
            report("security", none, f"{document}: with the asset None, there is no other asset, no actor, no "
                   "trust and no boundary")


def check_security(index):
    """Each security.md: a section with Exposes: is a boundary; a section
    without it holds threats under a boundary of a domain it depends on,
    any at the top level; assets and actors have a name, which Trust:
    uses; a threat is a tagged item of Threats:, with its ruling, whose
    nested paths cite statements, never a threat."""
    check_no_asset(index)
    boundaries = {}   # domain -> slugs of its boundaries
    borrowed = []     # (domain, slug, name, origin, base)
    actors = {}       # domain -> names of its actors, in lower case
    trusted = []      # (domain, name, origin)
    for rel, lines in sorted(index.tree.items()):
        domain, kind, base = doc_parts(rel)
        if kind != "security" or section_file(rel) == "map":
            continue
        own = boundaries.setdefault(domain, set())
        for sec in doc_sections(rel, lines):
            if not sec.general:
                if sec.has("Exposes"):
                    own.add(slug(sec.name))
                else:
                    borrowed.append((domain, slug(sec.name), sec.name, sec.origin, base))
            for word in ("Assets", "Actors", "Trust"):
                seen = set()
                for text, origin in clause_items(sec.clause(word)):
                    m = NAMED_ITEM.match(text)
                    if not m:
                        report("security", origin, f"{word}: an item is `<name>: <text>`")
                        continue
                    name = m.group(1).lower()
                    if word == "Trust":
                        trusted.append((domain, m.group(1), origin))
                    elif name in seen:
                        report("security", origin, f"{word}: {m.group(1)} is named twice")
                    seen.add(name)
                if word == "Actors":
                    actors.setdefault(domain, set()).update(seen)
            check_rulings(sec)
            threats = {o for _, o in sec.clause("Threats")}
            for text, origin in sec.lines:
                m = TAG.match(text)
                if m and (origin not in threats or text[:1].isspace()):
                    report("security", origin, f"[{m.group(2)}]: a threat is an item of Threats: "
                           "in the section of its boundary")
                m = PATH_ITEM.match(text)
                if m and origin in threats:
                    d = index.domain_of(m.group(1))
                    if m.group(1).strip("/")[len(d):].strip("/").split("/")[0] == "security":
                        report("security", origin, f"{m.group(1)}: a ruling cites statements, never a threat")
                    if m.group(1) in index.definitions:
                        report("security", origin, f"{m.group(1)}: a ruling cites statements, not a definition")
    for domain, name, origin in trusted:
        near = {domain, *index.deps(domain)} if domain else set(actors)
        if not any(name.lower() in actors.get(d, ()) for d in near):
            report("security", origin, f"Trust: {name} is no actor of Actors:")
    for domain, s_, name, origin, base in borrowed:
        if domain:
            known = set().union(*(boundaries.get(d, set()) for d in index.deps(domain)))
        else:
            known = set().union(*boundaries.values())
        if s_ not in known:
            report("security", origin, f"## {name}: a boundary has Exposes:, or is one of a domain "
                   f"{base} depends on")


# A limit of `Response times:`, an item of the list, not nested.
TOP_ITEM = re.compile(r"^(?:[-*]|\d+\.)\s")


def check_performance(index):
    """performance.md at the top level only, with its clauses; sizes
    untagged, their paths of sections of model.md; each limit
    of `Response times:` tagged; the paths of the limits and of `Load:`
    are of pages or calls, each in one limit."""
    timed = {path for _, stem, name, _, _, path in index.sections
             if stem == "api" or (stem == "ui" and name.startswith("Page "))}
    types = {path for _, stem, _, _, _, path in index.sections if stem == "model"}
    for rel, lines in sorted(index.tree.items()):
        domain, kind, base = doc_parts(rel)
        if kind != "performance":
            continue
        origin = lines[0][1] if lines else (rel, 0)
        if domain:
            report("performance", origin, f"{base}: performance.md is at the top level only")
        sec = anonymous(rel, lines)
        for word in ("Sizes", "Measured", "Response times"):
            if not sec.has(word):
                report("performance", origin, f"{base} has no {word}:")
        if len(clause_items(sec.clause("Measured"))) > 1:
            report("performance", origin, f"{base}: Measured: has one item")
        for text, o in clause_items(sec.clause("Sizes")):
            for path in CITE.findall(INLINE_CODE.sub("", text)):
                if path in index.targets and path not in types:
                    report("performance", o, f"{path}: a path of Sizes: is of a section of model.md")
        limits = {o for _, o in sec.clause("Response times")}
        for text, origin in sec.lines:
            m = TAG.match(text)
            if m and origin not in limits:
                report("performance", origin, f"[{m.group(2)}]: only a limit of Response times: is tagged")
            elif not m and origin in limits and TOP_ITEM.match(text):
                report("performance", origin, "a limit of Response times: is tagged")
        for word in ("Load", "Response times"):
            seen = set()
            for text, origin in clause_items(sec.clause(word)):
                for path in CITE.findall(INLINE_CODE.sub("", text)):
                    if path in index.targets and path not in timed:
                        report("performance", origin, f"{path}: an item of {word}: is on a page or a call")
                    elif path in seen and word == "Response times":
                        report("performance", origin, f"{path} is in two limits")
                    seen.add(path)


def check_protocols(index):
    """Each protocol has Goal: and How:; only a break is tagged."""
    for secs in interface_sections(index.tree, {"protocols"}).values():
        for sec in secs:
            breaks = {o for _, o in sec.clause("Breaks")}
            for text, origin in sec.lines:
                m = TAG.match(text)
                if m and origin not in breaks:
                    report("protocols", origin, f"[{m.group(2)}]: only a break, an item of Breaks:, is tagged")
            for word in () if sec.general else ("Goal", "How"):
                if not sec.has(word):
                    report("protocols", sec.origin, f"{sec.path}: a protocol has {word}:")


SHAPES = ("State", "Fields", "Entity", "One of", "Subset of")
BASE_TYPES = {"integer", "decimal", "string", "boolean", "date", "time"}
NAME = r"[^\W\d_][\w-]*"
ENUMERATION = re.compile(rf"one of {NAME}(?:, {NAME})*$")
# An item starting with code: "- `<field>: <type>`, <meaning>."
CODE_ITEM = re.compile(r"[-*]\s+`([^`]*)`(?:, .+|\.)?$")


def is_type(text):
    """Whether text is a type, as the grammar of model.md says."""
    if text in BASE_TYPES or WHOLE_PATH.match(text) or ENUMERATION.match(text):
        return True
    if text.startswith("map from "):
        rest = text[len("map from "):]
        return any(is_type(rest[:m.start()]) and is_type(rest[m.end():]) for m in re.finditer(" to ", rest))
    m = re.match(r"(?:optional|set of|list of) ", text)
    return bool(m) and is_type(text[m.end():])


def held_types(text):
    """The paths a field of this type holds: all but those in the key of
    a map."""
    if text.startswith("map from "):
        rest = text[len("map from "):]
        for m in re.finditer(" to ", rest):
            if is_type(rest[:m.start()]) and is_type(rest[m.end():]):
                return held_types(rest[m.end():])
        return set()
    m = re.match(r"(?:optional|set of|list of) ", text)
    if m:
        return held_types(text[m.end():])
    return {text} if WHOLE_PATH.match(text) else set()


def clause_items(lines):
    """The top items of a clause, each on one line: (text, origin)."""
    out = []
    for text, origin in lines:
        if TOP_ITEM.match(text):
            out.append([text.strip(), origin])
        elif out and text.strip():
            out[-1][0] += " " + text.strip()
    return out


def check_shape(sec):
    """The shape of a state or a type: its fields, its variants or the type it is a
    subset of, written as the grammar of model.md says, and a tag on
    each invariant."""
    if not any(sec.has(w) for w in SHAPES):
        report("model", sec.origin, f"{sec.path} has no shape: one of {', '.join(w + ':' for w in SHAPES)}")
    for word in SHAPES:
        found = clause_items(sec.clause(word))
        for text, origin in found:
            m = CODE_ITEM.match(text)
            code = m.group(1) if m else ""
            name, colon, type_ = code.partition(": ")
            if word == "Subset of":
                if not is_type(code):
                    report("model", origin, "an item of Subset of: is a type in backticks, e.g. `string`")
            elif not re.fullmatch(NAME, name) or not (colon or word == "One of"):
                form = "`<variant>` or `<variant>: <type>`" if word == "One of" else "`<field>: <type>`"
                report("model", origin, f"an item of {word}: is {form}, then `, <meaning>.` when needed")
            elif colon and not is_type(type_):
                report("model", origin, f"`{type_}` is no type: a section of a model.md, a base type, `one of a, b`, "
                       "`optional T`, `set of T`, `list of T` or `map from T to U`")
        if word == "Subset of" and len(found) > 1:
            report("model", found[1][1], "Subset of: names one type")
    if sec.has("Part") and not sec.has("State"):
        report("model", sec.origin, f"{sec.path}: only a state has Part:")
    for text, origin in clause_items(sec.clause("Invariants")):
        if not TAG.match(text):
            report("model", origin, "an invariant without a tag")


def check_model(index):
    """The form of model.md: tags in its Invariants: and Definitions:
    clauses, each type in its shape; a domain has a state, or a first
    section with the description that it stores nothing; entities are held
    in a state; types are sections of a model.md."""
    for path, origin in index.types:
        if not re.search(r"(?:^|/)model/[a-z0-9-]+$", path):
            report("model", origin, f"{path} is used as a type, but is no section of a model.md")
    states = model_states(index)
    for (document, _), secs in interface_sections(index.tree, {"model"}).items():
        domain = doc_parts(secs[0].rel)[0]
        sections = [sec for sec in secs if not sec.general]
        for sec in sections:
            allowed = {o for w in ("Invariants", "Definitions", STATEMENTS) for _, o in sec.clause(w)}
            for text, origin in sec.lines:
                t = TAG.match(text)
                if t and origin not in allowed:
                    report("model", origin, f"tag [{t.group(2)}] outside the Invariants:, Definitions: and "
                           "Statements: clauses")
            if sec.description != STATELESS or sec.clauses:
                check_shape(sec)
        # the files of _model/ have no first one
        first = sections if section_file(secs[0].rel) else sections[:1]
        stateless = [sec for sec in first if sec.description == STATELESS]
        if bool(states[domain]) == bool(stateless) or any(sec.clauses for sec in stateless):
            report("model", (sections or secs)[0].origin, f"{document}: a domain has a section with State:, what it "
                   f"stores, or its first section says only `{STATELESS}`")
        check_states(index, domain, states)
        held = set()
        for text, _ in (it for state in states[domain] for it in clause_items(state.clause("State"))):
            m = CODE_ITEM.match(text)
            held |= held_types(m.group(1).partition(": ")[2]) if m else set()
        for sec in sections:
            if sec.has("Entity") and sec.path not in held:
                report("model", sec.origin, f"entity {sec.path} is held in no field of a state of its domain")


def check_states(index, domain, states):
    """The name of a state is unique among its domain and those it depends
    on; with several parts, each has its own, one state per part."""
    near = {}   # name -> the first state that has it
    for d in index.deps(domain) if domain else [d for d in states if d]:
        for state in states.get(d, []):
            near.setdefault(slug(state.name), state)
    several, seen = software_parts(index), {}
    for state in states[domain]:
        other = near.setdefault(slug(state.name), state)
        if other is not state:
            report("model", state.origin, f"the state {state.path} has the name of {other.path}")
        on = part_items(state)
        if several and len(on) != 1:
            report("model", state.origin, f"{state.path}: with several parts, a state has Part:, its one part")
        for part, origin in on:
            if part in seen:
                report("model", origin, f"{state.path} and {seen[part].path}: one state per part in a domain")
            seen[part] = state


def definitions(lines):
    """The (tag, origin, signature) of each item of the Definitions:
    clauses of a document; the tag or the signature is None when
    missing."""
    label, code = None, False
    for i, (text, origin) in enumerate(lines):
        if is_fence(text):
            code = not code
        elif code:
            continue
        elif text.startswith("#") or CLAUSE.match(text):
            m = CLAUSE.match(text)
            label = m and m.group(1)
        elif label == "Definitions" and TOP_ITEM.match(text):
            t = TAG.match(text)
            yield t and t.group(2), origin, signature(Index.statement(lines, i))


def check_definitions(index):
    """A definition is a tag and its signature, under the same name,
    which is unique among its domain and the domains it depends on. A
    call names one definition of these, at the top level of any domain,
    and gives each of its arguments."""
    defined, uses = {}, []   # domain -> name -> its parameters; (domain, name, count, origin)
    origins = []             # (domain, name, origin)
    for rel, lines in index.tree.items():
        domain, kind, _ = doc_parts(rel)
        if kind not in DEFINITION_USERS:
            continue
        for tag, origin, sig in definitions(lines):
            if not sig:
                report("definitions", origin, "a definition is `[<tag>]`, then its signature in backticks and `:`, "
                       "e.g. [expired] `expired(session: /model/session, t: time): boolean`: ...")
                continue
            name, params, _ = sig
            if name != tag:
                report("definitions", origin, f"[{tag}] defines `{name}`: the tag is the name of the definition")
            if name in defined.setdefault(domain, {}):
                where = f"/{domain}" if domain else "the top level"
                report("definitions", origin, f"`{name}` is defined twice in {where}")
            else:
                defined[domain][name] = params
                origins.append((domain, name, origin))
        for code, origin in code_spans(lines):
            uses += [(domain, name, count, origin) for name, count in calls(code)]
        prose, span = [], False
        fenced = False
        for text, origin in lines:
            if is_fence(text):
                fenced, span = not fenced, False
                continue
            if fenced:
                continue
            if not text.strip() or text.startswith("#"):
                span = False
            plain, span = strip_code(text, span)
            prose.append((plain, origin))
        joined = "\n".join(t for t, _ in prose)
        for m in BOLD.finditer(joined):
            report("definitions", prose[joined.count("\n", 0, m.start())][1],
                   f"**{' '.join(m.group(1).split())}**: no name is in bold; a definition is used by a call")

    def reach(domain):
        return list(dict.fromkeys([domain, *index.deps(domain)])) if domain else list(defined)

    for domain, name, origin in origins:
        for other in reach(domain) if domain else []:
            if other != domain and name in defined.get(other, {}):
                report("definitions", origin, f"`{name}` is also defined in /{other}, which /{domain} depends on")
    for domain, name, count, origin in uses:
        found = [d for d in reach(domain) if name in defined.get(d, {})]
        if not found:
            where = f"/{domain} or a domain it depends on" if domain else "any domain"
            report("definitions", origin, f"`{name}(...)` calls no definition of {where}")
        elif domain in found or len(found) == 1:
            params = defined[domain if domain in found else found[0]][name]
            if len(params) != count:
                report("definitions", origin, f"`{name}` takes {len(params)} argument(s), not {count}")
        else:
            report("definitions", origin, f"`{name}(...)` is ambiguous: defined in "
                   + " and ".join(f"/{d}" for d in found))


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
    without a patch names its typical plan or is done."""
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
        elif not done and n not in ps and not NO_PATCH_PLAN.search(text):
            report("outline", origin, f"increment {n} has no patch and no typical plan")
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
        ext = sorted(own for _, p, own, _ in index.refines if p == path)
        lines.append(f"  {path}: dependents {', '.join(deps) or 'none'}; "
                     f"refinements {', '.join(ext) or 'none'}")
    if lines:
        print(f"Changed operations, {label}:")
        print("\n".join(lines))


def spec_checks(tree):
    """The index of a tree, and the findings of its checks: without a root,
    those of check_root alone."""
    held = {}

    def run():
        index = held["index"] = Index(tree)
        if not check_root(index):
            return
        check_paths(index)
        check_form(index)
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
        check_protocols(index)
        check_local_names(index)
    found = capture(run)
    return held["index"], found


def earlier_targets(tree):
    """The paths of a tree, its findings left out."""
    held = []
    capture(lambda: held.append(Index(tree)))
    return held[0].targets


def cmd_spec(args):
    docs = load_tree(DOCS)
    index, found = spec_checks(docs)
    findings.extend(found)
    if index.root is None:
        return
    check_no_future_in_docs()
    check_file_or_folder(DOCS)
    check_mockups(DOCS, index)
    check_reach(index)
    earlier = tree_from_git(args.base)
    base_ops = operations(earlier)
    list_changes(f"{DOCS}/ since {args.base}", index, base_ops, operations(docs))
    state = open_patch() if TOP is not None else None
    if state:
        report("open", (state["feature"], 0),
               f"increment {state['n']} is open in {DOCS}/: run save or close before any commit")
    if not FUTURE.is_dir():
        return
    features = sorted(p for p in FUTURE.iterdir() if p.is_dir())
    before = None   # the paths of docs/ at the base, when needed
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
            if last.root is None:
                break
            known = {key(f) for f in step}
            after = operations(applied)
            list_changes(f"{patch.as_posix()}", last, ops, after)
            ops = after
        backlog = feature / "BACKLOG.md"
        if backlog.exists():
            span = changes = False
            for text, origin in read_lines(backlog):
                if not text.strip() or text.startswith("#"):
                    span = False
                if re.match(r"##?\s", text):
                    changes = bool(CHANGES.match(text))
                plain, span = strip_code(text, span)
                for c in CITE.findall(plain):
                    if c not in last.targets and c not in index.targets:
                        # a migration names there what it replaces, gone from
                        # docs/ while its patch is open and once it lands
                        if changes and before is None:
                            before = earlier_targets(earlier)
                        if changes and c in before:
                            continue
                        report("paths", origin, f"{c} does not resolve")


def key(finding):
    """A finding without its line number, which a patch shifts."""
    return finding[0], finding[1], finding[3]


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


def python_spans(lines):
    """The comment_spans of Python code, where a `#` in a string starts no
    comment; None when Python cannot read it."""
    spans = [(0, 0)] * len(lines)
    source = iter([text.rstrip("\r\n") + "\n" for text in lines])
    try:
        for token in tokenize.generate_tokens(lambda: next(source, "")):
            if token.type == tokenize.COMMENT:
                spans[token.start[0] - 1] = token.start[1] + 1, token.end[1]
    except (tokenize.TokenError, SyntaxError):
        return None
    return spans


def comment_spans(lines, path):
    """Where the comment of each line is, (start, end), empty for none:
    after `#` or `//`, or inside `/* */` or `<!-- -->`. Tests cite paths
    in a comment. In a .py file, the comments are those of Python."""
    spans = python_spans(lines) if path.suffix == ".py" else None
    if spans is not None:
        yield from spans
        return
    block = False
    for text in lines:
        start = 0
        if not block:
            m = COMMENT.search(text)
            if not m:
                yield 0, 0
                continue
            start, block = m.end(), m.group(0) in ("/*", "<!--")
        end = re.compile(r"\*/|-->").search(text, start) if block else None
        block = block and not end
        yield start, end.start() if end else len(text)


def comments(lines, path):
    """The comment of each line, "" for none."""
    for text, (start, end) in zip(lines, comment_spans(lines, path)):
        yield text[start:end]


def cmd_tests(args):
    index = Index(load_tree(DOCS))
    if not check_root(index):
        return
    known = set(index.domains) | {t.strip("/").split("/")[0] for t in index.targets}
    cites = {}  # each path cited, to the comments citing it
    for f in expand(args.files) if args.files else default_test_files():
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for n, text in enumerate(comments(lines, f), 1):
            for c in TEST_CITE.findall(QUOTED.sub("", text)):
                if c.strip("/").split("/")[0] not in known:
                    continue
                if c in index.targets:
                    cites.setdefault(c, []).append((f.as_posix(), n))
                else:
                    report("coverage", (f.as_posix(), n), f"{c} does not resolve")
    cited = set(cites)
    # a threat a scenario plays is covered by the test of that scenario
    cited |= {path for scenario, path, _ in index.plays if scenario in cited}
    # a case a refinement lists is covered by the tests of the refinement
    applied = {m.group(1) for _, _, stmt, _, _ in index.tags if (m := APPLIES.match(stmt))}
    # an unspecified case, and the line of an interface answering it, have no test
    # and so does a case of a refinement listing one
    cases = [(f"{op.path}/{slug(c.tag)}", c) for op in parse_operations(index.tree).values() for c in op.cases]
    open_cases = {p for p, c in cases if c.unspecified and not c.cited}
    while more := {p for p, c in cases if c.cited in open_cases and p not in open_cases}:
        open_cases |= more
    for path, origin, stmt, stem, untested in index.tags:
        if path in open_cases or UNSPECIFIED_LINE.match(stmt):
            if path in cited:
                report("coverage", origin, f"{path} is unspecified: no test cites it")
        elif untested and path in cited:
            section = path.rpartition("/")[0]
            if stem == "technical":
                message = f"{path}: no test cites a technical rule; to explain a setup, cite its section, {section}"
            else:
                message = (f"{path} is tagged !, cited by no test; if this test checks it, drop the !, "
                           f"else cite its section, {section}")
            # a threat only a scenario plays has no comment to point at
            for place in cites.get(path, [origin]):
                report("coverage", place, message)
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
        heading = re.match(r"#+", lines[i])   # an event of ui.md, up to the next heading
        base, body = -1 if heading else indent_of(lines[i]), [lines[i].strip()]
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
    those whose text uses one of them: a definition by a call, a tag by
    its path."""
    index, now = blocks(after)
    _, then = blocks(before)
    changed = {p for p, text in now.items() if then.get(p) != text}
    path_of = {origin: path for path, origin, *_ in index.tags}
    names = {}   # name of a definition -> its paths
    for lines in after.values():
        for _, origin, sig in definitions(lines):
            if sig and origin in path_of:
                names.setdefault(sig[0], set()).add(path_of[origin])
    called = {p: {name for code, _ in code_spans([(t, None) for t in text.split("\n")])
                  for name, _ in calls(code)} for p, text in now.items()}
    tags = set(path_of.values())
    while True:
        used = {n for n, paths in names.items() if paths & changed}
        more = set()
        for path, text in now.items():
            if path in changed or path not in tags:
                continue
            cited = set(CITE.findall(text))
            if called[path] & used or cited & changed & tags:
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
        for text in comments(lines, f):
            if set(TEST_CITE.findall(QUOTED.sub("", text))) & changed:
                out.add(f.as_posix())
                break
    for f in sorted(out):
        print(f)


# recite

PATHS = "paths.txt"   # in the folder of a feature: its paths that move
MOVE = re.compile(r"^(/\S+)\s+->\s+(.+?)\s*$")


def read_moves(path):
    """The moves of the table, old path -> (its new paths, its origin). A
    line is `<old> -> <new>`, several new paths separated by commas, or
    `none`; `<old>/* -> <new>/*` moves every path below."""
    moves = {}
    for text, origin in read_lines(path):
        if not text.strip() or text.startswith("#"):
            continue
        m = MOVE.match(text)
        new = [n.strip() for n in m.group(2).split(",")] if m else []
        if not m or (new != ["none"] and not all(n.startswith("/") for n in new)):
            report("recite", origin, "a line is `<old> -> <new>`, `<old> -> <new>, <new>` or `<old> -> none`")
        elif any(p.endswith("/*") for p in (m.group(1), *new)) and not (
                len(new) == 1 and m.group(1).endswith("/*") and new[0].endswith("/*")):
            report("recite", origin, "`/*` stands at the end of both paths, with one new path")
        elif m.group(1) in moves:
            report("recite", origin, f"{m.group(1)} has two lines")
        else:
            moves[m.group(1)] = ([] if new == ["none"] else new, origin)
    return moves


def moved(path, moves):
    """The new paths of a path, and the origin of its line: its own, else
    the longest `/*` above it; None when it has none."""
    if path in moves:
        return moves[path]
    above = path
    while above := above.rpartition("/")[0]:
        if f"{above}/*" in moves:
            (new,), origin = moves[f"{above}/*"]
            return [new[:-1] + path[len(above) + 1:]], origin
    return None


def rewrite(lines, path, moves, by_hand):
    """The lines, line ends kept, each citation with one new path
    rewritten; by_hand(n, path, new) for one with several or none. A line
    that only repeats a citation of the comment lines above it is dropped
    when the rewriting made it so."""
    out, above = [], {}   # the paths cited alone on a comment line, to whether rewritten
    for n, (text, (start, end)) in enumerate(zip(lines, comment_spans(lines, path)), 1):
        shown = QUOTED.sub(lambda m: '"' * len(m.group(0)), text[start:end])
        new_text, last, changed = text[:start], 0, False
        for m in TEST_CITE.finditer(shown):
            found = moved(m.group(0), moves)
            if not found:
                continue
            if len(found[0]) != 1:
                by_hand(n, m.group(0), found[0])
                continue
            new_text += text[start + last:start + m.start()] + found[0][0]
            last, changed = m.end(), changed or found[0][0] != m.group(0)
        new_text += text[start + last:]
        alone = text[:start].strip() in ("#", "//", "*") and TEST_CITE.fullmatch(
            new_text[start:].strip())
        if not alone:
            above = {}
        elif alone.group(0) in above and (changed or above[alone.group(0)]):
            continue
        else:
            above[alone.group(0)] = changed
        out.append(new_text)
    return out


def cmd_recite(args):
    """Checks the table of a feature against the citations of the tests and
    docs/ with the feature applied; with --write, rewrites them."""
    need_git()
    feature = feature_dir(args.feature)
    table = feature / PATHS
    if not table.is_file():
        sys.exit(f"No {table.as_posix()}.")
    if args.write and patches(feature):
        sys.exit(f"{feature.as_posix()} still has patches: integrate them first.")
    moves = read_moves(table)
    tree = worktree_tree()
    for _, patch, tree in stack(feature, tree):
        if tree is None:
            sys.exit(f"{patch.as_posix()} does not apply.")
    indexes = []
    capture(lambda: indexes.extend((Index(load_tree(DOCS)), Index(load_git_tree(tree, DOCS.as_posix())))))
    after = indexes[1]
    known = {t.strip("/").split("/")[0] for i in indexes for t in (*i.targets, *i.domains)}
    known |= {old.split("/")[1] for old in moves}
    for new, origin in moves.values():
        for path in new:
            if not path.endswith("/*") and path not in after.targets:
                report("recite", origin, f"{path} does not resolve")
    if args.write and findings:   # a wrong table rewrites nothing
        return
    count = 0
    for f in expand(args.files) if args.files else default_test_files():
        try:
            text = f.read_bytes().decode("utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        lines = text.splitlines(keepends=True)
        for n, comment in enumerate(comments(lines, f), 1):
            for c in TEST_CITE.findall(QUOTED.sub("", comment)):
                found = moved(c, moves)
                if not found:
                    if c.split("/")[1] in known and c not in after.targets:
                        report("recite", (f.as_posix(), n), f"{c} moves, and has no line in {PATHS}")
                elif any(new not in after.targets for new in found[0]):
                    report("recite", (f.as_posix(), n), f"{c} becomes {', '.join(found[0])}, which does not resolve")
        if args.write:
            def by_hand(n, path, new):
                report("recite", (f.as_posix(), n), f"{path}: choose by hand, "
                       + (f"among {', '.join(new)}" if new else "its statement is gone"))
            written = "".join(rewrite(lines, f, moves, by_hand))
            if written != text:
                f.write_bytes(written.encode("utf-8"))
                count += 1
    if args.write:
        print(f"{count} file(s) rewritten. Run it once: a second run would move a path twice.")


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


def increment_number(text):
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("the number of an increment is 1 or more")
    return number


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
    opened.add_argument("n", nargs="?", type=increment_number)
    sub.add_parser("save")
    sub.add_parser("close")
    integrate = sub.add_parser("integrate")
    integrate.add_argument("feature")
    render = sub.add_parser("render")
    render.add_argument("feature")
    render.add_argument("out", nargs="?")
    render.add_argument("--to", type=int)
    recite = sub.add_parser("recite")
    recite.add_argument("feature")
    recite.add_argument("--write", action="store_true")
    recite.add_argument("files", nargs="*")
    args = parser.parse_args()
    global TOP, DOCS_GIT, PREFIX, DOCS, FUTURE
    root, DOCS, FUTURE = project_root()
    # the paths given are read from where the script runs, before moving to the root
    if args.cmd in ("tests", "impacted", "recite"):
        args.files = [os.path.relpath(Path(f).resolve(), root) for f in args.files]
    if args.cmd == "open":
        args.name = feature_named(args.feature, root)
    if args.cmd in ("integrate", "render", "recite"):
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
     "close": cmd_close, "integrate": cmd_integrate, "render": cmd_render, "recite": cmd_recite}[args.cmd](args)
    for check, file, line, message in notices:
        print(f"Notice [{check}] {file}:{line}: {message}")
    for check, file, line, message in findings:
        print(f"[{check}] {file}:{line}: {message}")
    if findings or args.cmd in ("spec", "tests", "recite"):
        print(f"{len(findings)} finding(s)." if findings else "All checks pass.")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
