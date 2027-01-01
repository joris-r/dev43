"""Tests of scripts/check.py: the default layout, and the folders
declared by .dev43.toml. Run: python3 tests/run.py"""
import itertools
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parent.parent / "scripts" / "check.py"

OPERATIONS = """# App: operations

## Add

Cases:
- [adds] Effect: a new task.
"""
TECHNICAL = """# Common: technical

Stack:
- Python 3.13.

Test levels:
- Unit: pytest; it observes the results and the state.

Test budget:
- Unit: at most 1 min.

Checks:
- Full: `pytest`.
"""
NO_ASSETS = "# App: security\n\nAssets:\n- None: nothing to defend.\n"


# Every document, listed in each README.md: one that is not there is no finding.
DOCUMENTS = "\nDocuments:\n" + "".join(
    f"- [{name}]({name}): {name}.\n" for kind in ("model", "operations", "migrations", "ui", "api", "api-cli",
    "api-web", "api-worker", "api-public", "api-job", "outbound", "protocols", "contents", "design", "scenarios",
    "technical", "security", "performance") for name in (f"{kind}.md", f"_{kind}/"))
README = f"""# App: index

Keeps the tasks of one user.

Non-goals:
- Sharing.

Depends on:
- [/common](common/README.md): how it is built.
{DOCUMENTS}"""


def readme(domain, *deps):
    """The README.md of a domain, depending on common and on deps."""
    text = f"# {domain.capitalize()}: index\n"
    deps = ("common", *deps) if domain != "common" else deps
    if deps:
        text += "\nDepends on:\n" + "".join(f"- [/{d}](../{d}/README.md): {d}.\n" for d in deps)
    return text + DOCUMENTS
TEST = "def test_add():  # /operations/add/adds\n    pass\n"
BACKLOG = "# Feature\n\n## Outline\n\n1. Remove: removes a task.\n"


class Project(unittest.TestCase):
    """A git repository holding a project at `project` below its root."""
    project = ""
    docs = "docs"
    future = "docs_future"
    config = None

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="dev43-test-")
        self.top = Path(self.tmp.name)
        self.root = self.top / self.project
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        if self.config is not None:
            self.write(".dev43.toml", self.config)
        self.write(f"{self.docs}/operations.md", OPERATIONS)
        self.write(f"{self.docs}/README.md", README)
        self.write(f"{self.docs}/common/README.md", readme("common"))
        self.write(f"{self.docs}/common/technical.md", TECHNICAL)
        self.write(f"{self.docs}/security.md", NO_ASSETS)
        self.write("tests/test_add.py", TEST)
        self.write(f"{self.future}/BACKLOG.md", "# Backlog\n")
        self.commit()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def domain(self, name, *deps):
        """Writes the README.md of a domain, and declares it at the top level."""
        self.write(f"{self.docs}/{name}/README.md", readme(name, *deps))
        top, line = self.read(f"{self.docs}/README.md"), f"- [/{name}]({name}/README.md): {name}.\n"
        if line not in top:
            self.write(f"{self.docs}/README.md", top.replace("Depends on:\n", "Depends on:\n" + line))

    def map(self, folder, *files):
        """Writes the README.md of a folder of one kind, listing its files."""
        domain, kind = folder.rpartition("/")[::2]
        self.write(f"docs/{folder}/README.md", f"# {domain.capitalize() or 'App'}: {kind[1:]} index\n\nSections:\n"
                   + "".join(f"- [{f}]({f}.md)\n" for f in files))

    def read(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.top, check=True,
                              capture_output=True, text=True).stdout

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "state")

    def check(self, *args, cwd="", code=0):
        """The output; code None accepts any."""
        out = subprocess.run([sys.executable, str(CHECK), *args], cwd=self.root / cwd,
                             capture_output=True, text=True)
        self.assertIn(out.returncode, (0, 1) if code is None else (code,), out.stdout + out.stderr)
        return out.stdout + out.stderr


class DefaultLayout(Project):

    def test_spec_and_tests_pass(self):
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))

    def test_a_wrapped_guard_may_start_with_a_number(self):
        self.write("docs/operations.md", "# App: operations\n\n## Add\n\nCases:\n"
                   "1. [heavy] When the task weighs more than\n   30 kg.\n"
                   "2. [adds] Otherwise:\n   - Effect: a new task.\n")
        self.write("tests/test_add.py", "# /operations/add/heavy\n# /operations/add/adds\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_an_uncited_tag_is_reported(self):
        self.write("tests/test_add.py", "def test_add():\n    pass\n")
        out = self.check("tests", code=1)
        self.assertIn("/operations/add/adds has no test", out)

    def test_a_quoted_path_is_no_citation(self):
        self.write("tests/test_add.py", TEST + 'ROUTE = "/operations/signin"\n')
        self.assertIn("All checks pass.", self.check("tests"))
        self.write("tests/test_add.py", TEST + "# /operations/signin\n")
        self.assertIn("/operations/signin does not resolve", self.check("tests", code=1))

    def test_an_outline_increment_without_a_patch_names_its_shape(self):
        for shape in ("code-only", "tests-only", "fix"):
            self.write(f"{self.future}/tools/BACKLOG.md",
                       f"# Tools\n\n## Outline\n\n1. Lint: `{shape}`, the linter runs.\n")
            self.assertIn("All checks pass.", self.check("spec"))
        for shape in ("direct", "full"):
            self.write(f"{self.future}/tools/BACKLOG.md",
                       f"# Tools\n\n## Outline\n\n1. Lint: `{shape}`, the linter runs.\n")
            self.assertIn("increment 1 has no patch and no typical plan", self.check("spec", code=1))

    def test_a_file_of_docs_future_is_no_test(self):
        self.write(f"{self.future}/test-notes/BACKLOG.md", "# Notes\n\n/operations/nothing\n")
        out = self.check("tests")
        self.assertNotIn("/operations/nothing", out)


class Nested(Project):
    docs = "TECH_DOC/DEV43/docs"
    future = "TECH_DOC/DEV43/docs_future"
    config = 'specification = "TECH_DOC/DEV43/docs"\nfuture = "TECH_DOC/DEV43/docs_future"\n'

    def test_checks_from_the_root(self):
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))

    def test_checks_from_below(self):
        for cwd in ("tests", "TECH_DOC/DEV43", self.docs):
            self.assertIn("All checks pass.", self.check("tests", cwd=cwd))

    def test_tests_outside_the_folders_are_read(self):
        self.write("tests/test_add.py", "def test_add():\n    pass\n")
        self.assertIn("/operations/add/adds has no test", self.check("tests", code=1))

    def test_the_declared_folders_hold_no_test(self):
        self.write(f"{self.docs}/testing.md", "# Testing\n\n/operations/nothing\n")
        self.write(f"{self.future}/test-notes/BACKLOG.md", "# Notes\n\n/operations/nothing\n")
        out = self.check("tests")
        self.assertNotIn("/operations/nothing", out)

    def test_docs_citing_the_future_folder(self):
        self.write(f"{self.docs}/README.md", README + "\nDocuments:\n- See docs_future/BACKLOG.md.\n")
        self.assertIn("cites TECH_DOC/DEV43/docs_future/", self.check("spec", code=1))

    def test_open_save_round_trip(self):
        feature = f"{self.future}/remove"
        self.write(f"{feature}/BACKLOG.md", BACKLOG)
        self.commit()
        before = self.read(f"{self.docs}/operations.md")
        self.assertIn("Opened", self.check("open", "remove", "1"))
        self.assertIn("is open", self.check("spec", code=1))
        self.write(f"{self.docs}/operations.md", before + "\n## Remove\n\nCases:\n- [removes] Effect: a task is removed.\n")
        self.assertIn("Saved", self.check("save"))
        self.assertEqual(self.read(f"{self.docs}/operations.md"), before)
        patch = self.read(f"{feature}/1.patch")
        self.assertIn(f"+++ b/{self.docs}/operations.md", patch)
        self.check("spec")   # the patch applies
        self.check("open", "remove", "1")
        self.assertIn("[removes]", self.read(f"{self.docs}/operations.md"))
        self.check("save")
        self.assertEqual(self.read(f"{feature}/1.patch"), patch)
        out = self.root / "out"
        self.check("render", "remove", str(out))
        self.assertIn("[removes]", (out / "operations.md").read_text(encoding="utf-8"))
        self.check("integrate", "remove")
        self.assertIn("[removes]", self.read(f"{self.docs}/operations.md"))
        self.assertFalse((self.root / feature / "1.patch").exists())


    # /operations/close-patch/closed
    # /api/close-patch/closed
    def test_close_discards_the_edits(self):
        feature = f"{self.future}/remove"
        ops = f"{self.docs}/operations.md"
        self.write(f"{feature}/BACKLOG.md", BACKLOG)
        self.commit()
        before = self.read(ops)
        self.assertIn("No feature is open", self.check("close", code=1))
        self.check("open", "remove", "1")
        self.write(ops, before + "\n## Remove\n\nCases:\n- [removes] Effect: a task is removed.\n")
        self.check("save")
        patch = self.read(f"{feature}/1.patch")
        self.check("open", "remove", "1")
        self.assertNotIn("git restore", self.check("close"))   # no edit
        self.assertEqual(self.read(ops), before)
        self.check("open", "remove", "1")
        edited = self.read(ops) + "\n<<<<<<< ours\n"   # save refuses it
        self.write(ops, edited)
        self.write(f"{self.docs}/new.md", "# New\n")
        self.assertIn("Resolve first", self.check("save", code=1))
        out = self.check("close")
        self.assertEqual(self.read(ops), before)
        self.assertFalse((self.root / self.docs / "new.md").exists())
        self.assertEqual(self.read(f"{feature}/1.patch"), patch)
        self.assertNotIn("is open", self.check("spec"))
        self.check("open", "remove", "1")
        command = out.split("`")[1].split()
        subprocess.run(command, cwd=self.root, check=True)
        self.assertEqual(self.read(ops), edited)
        self.assertTrue((self.root / self.docs / "new.md").exists())


    # /operations/close-patch/closed
    def test_close_after_a_commit_outside_docs(self):
        ops = f"{self.docs}/operations.md"
        self.write(f"{self.future}/remove/BACKLOG.md", BACKLOG)
        self.commit()
        before = self.read(ops)
        removes = before + "\n## Remove\n\nCases:\n- [removes] Effect: a task is removed.\n"
        self.check("open", "remove", "1")
        self.write(ops, removes)
        self.check("save")
        for n, edit in enumerate(("", "\nMore.\n")):
            self.check("open", "remove", "1")
            self.write("notes.txt", f"{n}\n")
            for args in (["add", "notes.txt"],
                         ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "notes"]):
                subprocess.run(["git", *args], cwd=self.root, check=True)
            self.write(ops, removes + edit)
            out = self.check("close")
            self.assertEqual("Edits discarded" in out, bool(edit), out)
            self.assertEqual(self.read(ops), before)


    def staged(self):
        return self.git("diff", "--cached", "--name-only").split()

    def three_patches(self):
        """A feature whose 3 patches each edit operations.md and add a file."""
        self.write(f"{self.future}/remove/BACKLOG.md", BACKLOG)
        self.commit()
        for n in "123":
            self.check("open", "remove", n)
            ops = f"{self.docs}/operations.md"
            self.write(ops, self.read(ops) + f"\nLine {n}.\n")
            self.write(f"{self.docs}/new{n}.md", f"# New {n}\n")
            self.check("save")
        self.commit()

    # /operations/open-patch/opened
    # /operations/open-patch/earlier
    def test_open_stages_the_earlier_patches(self):
        self.three_patches()
        patch = self.read(f"{self.future}/remove/3.patch")
        self.check("open", "remove", "1")
        self.assertEqual(self.staged(), [])   # new1.md is only marked as new
        self.check("close")
        self.check("open", "remove", "3")
        diff = subprocess.run(["git", "diff", "--binary", "--full-index", "--no-renames",
                               "--relative", "--", self.docs], cwd=self.root, check=True,
                              capture_output=True, text=True).stdout
        self.assertEqual(diff, patch)
        cached = self.git("diff", "--cached")
        for text, shown in (("+Line 1.", True), ("+# New 2", True), ("Line 3.", False), ("# New 3", False)):
            self.assertEqual(text in cached, shown, text)
        self.check("save")
        self.assertEqual(self.read(f"{self.future}/remove/3.patch"), patch)
        self.assertEqual(self.git("status", "--porcelain"), "")

    # /operations/save-patch/saved
    # /operations/close-patch/closed
    def test_close_and_save_unstage_docs(self):
        self.three_patches()
        patch = self.read(f"{self.future}/remove/2.patch")
        self.write("notes.txt", "notes\n")
        self.git("add", "-A")   # staged outside docs/: open accepts it
        notes = self.staged()
        self.write(f"{self.docs}/draft.md", "# Draft\n")   # part of the base
        before = self.git("status", "--porcelain")
        for command in ("close", "save"):
            self.check("open", "remove", "2")
            self.git("add", "-A")
            self.check(command)
            self.assertEqual(self.staged(), notes)
            self.assertEqual(self.git("status", "--porcelain"), before)
            self.assertEqual(self.read(f"{self.future}/remove/2.patch"), patch)

    # /operations/open-patch/staged
    # /api/open-patch/staged
    def test_open_refuses_staged_docs(self):
        self.three_patches()
        self.write(f"{self.docs}/draft.md", "# Draft\n")
        self.git("add", "-A")
        before = self.git("status", "--porcelain")
        self.assertIn("are staged", self.check("open", "remove", "2", code=1))
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.assertIn("No feature is open", self.check("close", code=1))


class NestedInSubfolder(Nested):
    """The project in a subfolder of the git repository."""
    project = "app"

    def test_open_save_from_the_git_root(self):
        self.write(f"{self.future}/remove/BACKLOG.md", BACKLOG)
        self.commit()
        self.check("open", "remove", "1", cwd="tests")
        self.write(f"{self.docs}/operations.md", OPERATIONS + "\n## Remove\n\nCases:\n- [removes] Effect: a task is removed.\n")
        self.check("save", cwd="tests")
        patch = self.read(f"{self.future}/remove/1.patch")
        self.assertIn(f"+++ b/{self.docs}/operations.md", patch)


class DefaultInSubfolder(Project):
    project = "app"

    def test_round_trip(self):
        self.write(f"{self.future}/remove/BACKLOG.md", BACKLOG)
        self.commit()
        self.check("open", "remove", "1")
        self.write(f"{self.docs}/operations.md", OPERATIONS + "\n## Remove\n\nCases:\n- [removes] Effect: a task is removed.\n")
        self.check("save")
        self.assertIn("+++ b/docs/operations.md", self.read(f"{self.future}/remove/1.patch"))
        self.assertEqual(self.read(f"{self.docs}/operations.md"), OPERATIONS)


LINES = "".join(f"- Line {n}.\n" for n in range(1, 13))


class PatchEditing(Project):
    """A feature `labels`, and a file `lines.md` that its patches change."""
    ops = "docs/operations.md"
    lines = "docs/lines.md"
    folder = "docs_future/labels"

    def setUp(self):
        super().setUp()
        self.write(f"{self.folder}/BACKLOG.md", BACKLOG)
        self.write(self.lines, LINES)
        self.commit()

    def run_check(self, *args, cwd="", env=None):
        out = subprocess.run([sys.executable, str(CHECK), *args], cwd=self.root / cwd, env=env,
                             capture_output=True, text=True)
        self.assertNotIn("Traceback", out.stderr)
        return out

    def done(self, *args, cwd=""):
        """The stdout of a command that does what it is for."""
        out = self.run_check(*args, cwd=cwd)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        return out.stdout

    def refused(self, *args, cwd=""):
        """The stderr of a command that is refused and changes nothing."""
        before = self.everything()
        out = self.run_check(*args, cwd=cwd)
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertEqual(out.stdout, "")
        self.assertNotEqual(out.stderr, "")
        self.assertEqual(self.everything(), before)
        return out.stderr

    def files(self, folder="docs"):
        """The content of each file of a folder, ignored ones included."""
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in (self.root / folder).rglob("*") if p.is_file()}

    def index(self):
        return self.git("ls-files", "-s", "-z", "--", "docs"), self.git("diff", "--cached", "--", "docs")

    def everything(self):
        return self.files(), self.index(), self.files("docs_future")

    def edit(self, old, new, rel=None):
        rel = rel or self.lines
        text = self.read(rel)
        self.assertIn(old, text)
        self.write(rel, text.replace(old, new))

    def line(self, n, text):
        """Changes line n of lines.md, whatever it holds, conflicts aside."""
        lines = self.read(self.lines).splitlines()
        lines[n - 1] = f"- {text}"
        self.write(self.lines, "\n".join(lines) + "\n")

    def patch(self, n, change):
        """Writes patch n, change() making its edits once it is opened."""
        self.done("open", "labels", str(n))
        change()
        self.done("save")
        self.assertTrue((self.root / self.folder / f"{n}.patch").is_file())

    def three(self):
        """Patches 1, 2 and 3: patch n changes line 4n-2 and adds new<n>.md."""
        def change(n):
            self.line(4 * n - 2, f"Patch {n}.")
            self.write(f"docs/new{n}.md", f"# New {n}\n")
        for n in (1, 2, 3):
            self.patch(n, lambda: change(n))
        self.commit()

    def unsaved(self):
        """Edits of docs/ that the user has not committed: a file changed, one
        added, one deleted. None is where the patches of three() change."""
        self.write(self.ops, OPERATIONS + "\nUncommitted.\n")
        self.write("docs/draft.md", "# Draft\n")
        (self.root / "docs/security.md").unlink()

    def names(self, n):
        return f"{self.folder}/{n}.patch"

    def recovery(self, out):
        """The git command that gives the discarded edits back, if any."""
        found = re.search(r"`(git [^`]+)`", out)
        return shlex.split(found.group(1)) if found else None

    def recover(self, command, edited, *opening):
        """Opens the patch again, and checks that the command gives the edits."""
        self.assertIsNotNone(command)
        self.done("open", *opening)
        subprocess.run(command, cwd=self.root, check=True, capture_output=True)
        now = self.files()
        self.assertEqual({f: now.get(f) for f in edited}, edited)


class CommandLine(PatchEditing):

    # /api/general/name
    def test_a_feature_is_given_by_its_name_or_its_path(self):
        (self.root / "tests/labels").mkdir()
        for cwd, name in (("", "labels"), ("", "docs_future/labels"), ("", "docs_future/labels/"),
                          ("docs_future", "./labels"), ("tests", "../docs_future/labels"),
                          ("docs_future/labels", "."), ("tests", "labels"),
                          ("", str(self.root / "docs_future/labels"))):
            with self.subTest(cwd=cwd, name=name):
                self.assertIn(self.names(1), self.done("open", name, cwd=cwd))
                self.done("close", cwd=cwd)

    # /api/general/usage
    # /api/general/exit
    # /model/number/positive
    def test_a_wrong_command_line_gives_the_usage(self):
        before = self.everything()
        for args in ([], ["reopen"], ["open"], ["open", "labels", "one"], ["open", "labels", "1.5"],
                     ["open", "labels", "0"], ["open", "labels", "-1"]):
            with self.subTest(args=args):
                out = self.run_check(*args)
                self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
                self.assertIn("usage", (out.stdout + out.stderr).lower())
                self.assertEqual(self.everything(), before)
        self.refused("close")   # none was opened

    # /api/general/no-project
    # /api/general/exit
    def test_a_folder_in_no_project(self):
        with tempfile.TemporaryDirectory(prefix="dev43-test-") as tmp:
            inner = Path(tmp) / "docs-above" / "repository"
            inner.mkdir(parents=True)
            self.root = inner
            for git in (False, True):
                if git:   # a docs/ above the root of the git repository is not its project
                    subprocess.run(["git", "init", "-q"], cwd=inner, check=True)
                    (inner.parent / "docs").mkdir()
                for args in (["open", "labels"], ["save"], ["close"], ["spec"]):
                    with self.subTest(git=git, args=args):
                        out = self.run_check(*args)
                        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
                        self.assertNotEqual(out.stderr, "")

    # /api/general/no-git
    # /api/general/exit
    def test_a_project_in_no_git_repository(self):
        shutil.rmtree(self.top / ".git")
        before = self.files(), self.files("docs_future")
        for args in (["open", "labels"], ["save"], ["close"]):
            with self.subTest(args=args):
                out = self.run_check(*args)
                self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
                self.assertIn("git", out.stderr)
                self.assertEqual((self.files(), self.files("docs_future")), before)

    # /api/general/exit
    # /api/general/streams
    def test_a_finding_and_a_refusal_exit_with_1(self):
        self.write("tests/test_add.py", "# /operations/add/gone\n")
        out = self.run_check("tests")
        self.assertEqual(out.returncode, 1)
        self.assertIn("/operations/add/gone", out.stdout)
        out = self.run_check("save")
        self.assertEqual((out.returncode, out.stdout), (1, ""))
        self.assertNotEqual(out.stderr, "")
        out = self.run_check("open", "labels")
        self.assertEqual(out.returncode, 0)
        self.assertIn(self.names(1), out.stdout)


class OpenPatch(PatchEditing):

    # /operations/open-patch/already-open
    # /api/open-patch/already-open
    def test_a_patch_is_already_open(self):
        self.write("docs_future/other/BACKLOG.md", BACKLOG)
        self.done("open", "labels", "2")
        for args in (["labels"], ["other", "1"], ["nothing"]):
            with self.subTest(args=args):
                out = self.refused("open", *args)
                self.assertIn("labels", out)
                self.assertIn("save", out.lower())
                self.assertIn("close", out.lower())
        self.assertIn(self.names(2), self.done("close"))

    # /operations/open-patch/unknown
    # /api/open-patch/unknown
    # /api/general/name
    def test_an_unknown_feature(self):
        self.write("docs_future/notes/1.patch", "")   # without BACKLOG.md, no feature
        (self.root / "tests/labels").mkdir()   # the name of a feature, but not its folder
        for name in ("nothing", "notes", "tests/labels"):
            with self.subTest(name=name):
                self.assertIn(Path(name).name, self.refused("open", name))
        self.refused("close")

    # /operations/open-patch/unresolved
    # /api/open-patch/unresolved
    # /model/specification/unresolved
    def test_an_unresolved_specification_is_not_opened(self):
        self.write(".gitignore", "*.rej\n")
        left = {"docs/alone.md": b"a\n<<<<<<<\nb\n", "docs/end.md": b">>>>>>>\n",
                "docs/named.md": b"a\n<<<<<<< ours\n", "docs/sub/theirs.md": b">>>>>>> theirs",
                "docs/latin.md": b"caf\xe9\n<<<<<<< ours\n", "docs/\xe9t\xe9.md": b"<<<<<<< ours\n",
                "docs/lines.md.rej": b"rejected\n"}   # ignored by git, but read
        free = {"docs/middle.md": b"=======\n||||||| base\n", "docs/glued.md": b"<<<<<<<a\n>>>>>>>>\n",
                "docs/inside.md": b" <<<<<<< ours\nsee >>>>>>> theirs\n", "docs/rej.md": b"x\n"}
        for name, content in (left | free).items():
            (self.root / name).parent.mkdir(exist_ok=True)
            (self.root / name).write_bytes(content)
        out = self.refused("open", "labels")
        for name in left:
            self.assertIn(name, out)
        for name in free:
            self.assertNotIn(name, out)
        for name, content in left.items():
            with self.subTest(name=name):
                for other in left:
                    (self.root / other).unlink(missing_ok=True)
                (self.root / name).write_bytes(content)
                self.assertIn(name, self.refused("open", "labels"))
        (self.root / name).unlink()
        self.done("open", "labels")

    # /operations/open-patch/blocked
    # /api/open-patch/blocked
    # /model/specification/clashing
    def test_an_earlier_patch_that_clashes_blocks_the_opening(self):
        self.three()
        self.line(6, "Mine.")   # where patch 2 changes
        out = self.refused("open", "labels", "3")
        self.assertIn(self.names(2), out)
        self.assertNotIn(self.names(1), out)
        self.write("docs/new1.md", "# Mine\n")   # a file that patch 1 adds
        out = self.refused("open", "labels", "3")
        self.assertIn(self.names(1), out)
        self.assertNotIn(self.names(2), out)
        self.assertIn(self.names(1), self.refused("open", "labels", "2"))
        self.refused("close")

    # /operations/open-patch/ignored
    # /operations/open-patch/covered
    # /api/open-patch/ignored
    def test_an_ignored_file_is_not_overwritten(self):
        def first():
            self.line(2, "Patch 1.")
            for name in ("first.md", "removed.md", "box/in.md"):
                self.write(f"docs/{name}", "# Patch 1\n")

        def second():
            (self.root / "docs/removed.md").unlink()
            self.write("docs/second.md", "# Patch 2\n")
            self.write("docs/flat", "Patch 2\n")
        self.patch(1, first)
        self.patch(2, second)
        # where patch 1 adds a file, patch 2 deletes it, and patch 2 adds one; a
        # file where patch 1 has a folder, and the reverse for patch 2
        taken = ("docs/first.md", "docs/removed.md", "docs/second.md", "docs/box", "docs/flat/in.md")
        free = ("docs/free.md", "docs/boxes", "docs/sub/first.md")
        self.write(".gitignore", "".join(f"/{name}\n" for name in taken + free))
        self.commit()
        for name in free:
            self.write(name, "Ignored\n")
        before = self.files()

        def check(*names):
            for name in names:
                self.write(name, "Ignored\n")
            out = self.refused("open", "labels", "2")
            for name in names:
                self.assertIn(name, out)
            for name in free:
                self.assertNotIn(name, out)
            self.refused("close")   # none was opened
        for name in taken:
            with self.subTest(name=name):
                check(name)
            self.run_check("close")   # left open by a failure
            (self.root / name).unlink(missing_ok=True)
            shutil.rmtree(self.root / "docs/flat", ignore_errors=True)
        self.assertEqual(self.files(), before)
        check(*taken)
        for name in ("docs/first.md", "docs/removed.md", "docs/box"):
            (self.root / name).unlink()
        before = self.files()
        self.done("open", "labels", "1")   # which puts no file where patch 2 does
        self.assertEqual({n: c for n, c in self.files().items() if n in before and n != self.lines},
                         {n: c for n, c in before.items() if n != self.lines})
        self.done("close")
        self.assertEqual(self.files(), before)
        self.line(2, "Mine.")   # an earlier patch that clashes comes first
        out = self.refused("open", "labels", "2")
        self.assertIn(self.names(1), out)
        self.assertNotIn("docs/second.md", out)

    # /operations/open-patch/already-open
    # /operations/open-patch/unknown
    # /operations/open-patch/staged
    # /operations/open-patch/unresolved
    # /operations/open-patch/blocked
    def test_the_first_case_that_holds_applies(self):
        self.three()
        self.line(2, "Mine.")
        self.write("docs/left.md", "<<<<<<< ours\n")
        self.write("docs/new.md", "# New\n")
        self.git("add", "docs/new.md")
        self.assertIn("nothing", self.refused("open", "nothing"))
        self.assertNotIn("docs/left.md", self.refused("open", "labels", "3"))   # staged
        self.git("reset", "-q")
        out = self.refused("open", "labels", "3")
        self.assertIn("docs/left.md", out)
        self.assertNotIn(self.names(1), out)
        (self.root / "docs/left.md").unlink()
        self.assertIn(self.names(1), self.refused("open", "labels", "3"))

    # /operations/open-patch/opened
    # /operations/open-patch/target
    # /operations/open-patch/earlier
    # /api/open-patch/opened
    # /model/feature/ordered
    def test_the_patch_opened_and_those_before_it(self):
        def opened(*number):
            out = self.done("open", "labels", *number)
            for command in ("save", "close"):
                self.assertIn(command, out.lower())
            present = [n for n in (2, 9, 10) if f"Patch {n}." in self.read(self.lines)]
            self.done("close")
            return out, present
        new, present = opened()
        self.assertIn(self.names(1), new)   # no patch yet: a new one, number 1
        self.assertEqual(present, [])
        for n, where in ((9, 7), (2, 2), (10, 12)):
            self.patch(n, lambda: self.line(where, f"Patch {n}."))
        for number, name, expected in (((), 2, [2]), (("2",), 2, [2]), (("9",), 9, [2, 9]),
                                       (("10",), 10, [2, 9, 10]), (("5",), 5, [2]),
                                       (("1",), 1, []), (("11",), 11, [2, 9, 10])):
            with self.subTest(number=number):
                out, present = opened(*number)
                self.assertIn(self.names(name), out)
                self.assertEqual(present, expected)
        out, _ = opened("2")
        # the answer says whether the patch is new
        self.assertNotEqual(out.replace("2.patch", "1.patch"), new)

    # /operations/open-patch/opened
    def test_git_diff_shows_the_patch_alone_over_uncommitted_edits(self):
        self.three()
        self.unsaved()
        start = self.files() | {"docs/new1.md": b"# New 1\n",
                                self.lines: LINES.replace("Line 2.", "Patch 1.").encode()}
        self.done("open", "labels", "2")
        self.assertEqual(self.files(), start | {"docs/new2.md": b"# New 2\n", self.lines:
                         start[self.lines].replace(b"Line 6.", b"Patch 2.")})
        staged = self.git("ls-files", "-z", "--", "docs").split("\0")[:-1]
        self.assertEqual(set(staged), {*start, "docs/new2.md"})
        for name, content in start.items():
            self.assertEqual(self.git("show", f":{name}").encode(), content, name)
        self.assertEqual(self.git("diff", "--name-only").split(), [self.lines, "docs/new2.md"])
        self.assertNotIn("new2.md", self.git("diff", "--cached", "--name-only"))

    # /operations/open-patch/opened
    # /model/specification/applied
    # /model/specification/all-applied
    def test_a_patch_is_placed_by_a_3_way_merge(self):
        self.three()
        self.line(4, "Mine.")    # in the context of patches 1 and 2, which `git apply` refuses
        before = self.files()
        for n in (1, 2, 3):
            with self.subTest(n=n):
                self.done("open", "labels", str(n))
                expected = LINES.replace("Line 4.", "Mine.")
                for k in range(1, n + 1):
                    expected = expected.replace(f"Line {4 * k - 2}.", f"Patch {k}.")
                self.assertEqual(self.read(self.lines), expected)
                self.done("close")
                self.assertEqual(self.files(), before)

    # /model/specification/applied
    # /model/specification/all-applied
    def test_a_patch_without_a_change_blocks_no_other(self):
        self.three()
        self.write(self.names(2), "")
        self.done("open", "labels", "3")
        self.assertIn("Patch 3.", self.read(self.lines))
        self.done("close")
        self.done("open", "labels", "2")
        self.assertEqual(self.read(self.lines), LINES.replace("Line 2.", "Patch 1."))

    def unresolved(self):
        return {name for name, content in self.files().items() if name.endswith(".rej")
                or re.search(rb"^(<{7}|>{7})( |$)", content, re.M)}

    # /operations/open-patch/opened
    # /api/open-patch/opened
    # /api/general/exit
    def test_each_change_that_finds_no_place_is_left_to_resolve(self):
        image, other = b"\x89PNG\0one" * 9, b"\x89PNG\0two" * 9
        self.write("docs/old.md", "# Old\n\nText.\n")
        (self.root / "docs/image.png").write_bytes(image)
        self.commit()

        def change():
            self.line(2, "Patch.")
            self.write(self.ops, OPERATIONS + "\nPatch.\n")
            (self.root / "docs/image.png").write_bytes(image + b"\0patch")
            (self.root / "docs/added.png").write_bytes(image)
            self.write("docs/added.md", "# Added\n")
            (self.root / "docs/old.md").unlink()
        self.patch(1, change)
        self.commit()
        clean = self.done("open", "labels")
        self.done("close")
        clashes = {
            "a line": (self.lines, LINES.replace("Line 2.", "Mine.").encode()),
            "an image changed": ("docs/image.png", other),
            "an image added": ("docs/added.png", other),
            "a file added": ("docs/added.md", b"# Mine\n"),
            "a file deleted": ("docs/old.md", b"# Old\n\nMine.\n"),
            "a file missing": (self.lines, None),
            "an image missing": ("docs/image.png", None)}
        for clash, (name, content) in clashes.items():
            with self.subTest(clash=clash):
                self.run_check("close")   # left open by a failure of the one before
                self.git("checkout", "-q", "--", "docs")
                self.git("clean", "-fdxq", "--", "docs")
                if content is None:
                    (self.root / name).unlink()
                else:
                    (self.root / name).write_bytes(content)
                before = self.files()
                out = self.done("open", "labels")
                opened = self.files()
                self.assertNotEqual(out, clean)   # it says that changes are left
                left = self.unresolved()
                self.assertTrue(left)
                for file in left:   # of this change alone
                    self.assertEqual(Path(file).parent, Path(name).parent)
                    self.assertFalse(file.startswith(tuple({self.lines, self.ops, "docs/image.png",
                                     "docs/added.png", "docs/added.md", "docs/old.md"} - {name})), file)
                if name not in left:
                    self.assertEqual(opened.get(name), content)
                # the other changes have found their place
                self.assertIn("Patch.", self.read(self.ops))
                if name != "docs/image.png":
                    self.assertEqual((self.root / "docs/image.png").read_bytes(), image + b"\0patch")
                if name != "docs/added.png":
                    self.assertEqual((self.root / "docs/added.png").read_bytes(), image)
                if name != "docs/old.md":
                    self.assertFalse((self.root / "docs/old.md").exists())
                refusal = self.refused("save")
                for file in left:
                    self.assertIn(file, refusal)
                self.assertIsNone(self.recovery(self.done("close")))   # no edit
                self.assertEqual(self.files(), before)


class SavePatch(PatchEditing):

    # /operations/general/none-open
    # /operations/save-patch/none-open
    # /operations/close-patch/none-open
    # /api/save-patch/none-open
    # /api/close-patch/none-open
    def test_no_patch_is_open(self):
        for last in ("close", "save", None):
            self.refused("save")
            self.refused("close")
            if last:
                self.done("open", "labels")
                self.done(last)

    # /operations/save-patch/gone
    # /operations/close-patch/closed
    # /api/save-patch/gone
    def test_the_feature_is_deleted_while_open(self):
        self.three()
        self.unsaved()
        before = self.files()
        self.done("open", "labels", "2")
        self.write("docs/edit.md", "<<<<<<< ours\n")   # [gone] comes before [unresolved]
        edited = self.files()
        backlog = self.read(f"{self.folder}/BACKLOG.md")
        (self.root / self.folder / "BACKLOG.md").unlink()
        out = self.refused("save")
        self.assertIn("labels", out)
        self.assertIn("close", out.lower())
        self.assertNotIn("docs/edit.md", out)
        shutil.rmtree(self.root / self.folder)
        self.assertIn("labels", self.refused("save"))
        command = self.recovery(self.done("close"))
        self.assertEqual(self.files(), before)
        self.git("checkout", "-q", "--", "docs_future")
        self.assertEqual(self.read(f"{self.folder}/BACKLOG.md"), backlog)
        self.recover(command, edited, "labels", "2")

    # /operations/save-patch/unresolved
    # /api/save-patch/unresolved
    def test_an_unresolved_edit_is_not_saved(self):
        self.write(".gitignore", "*.rej\n")
        self.three()
        self.done("open", "labels", "2")
        self.write("docs/left.md", "<<<<<<< ours\n")
        self.write("docs/lines.md.rej", "rejected\n")
        self.write("docs/free.md", "=======\n")
        out = self.refused("save")
        self.assertIn("docs/left.md", out)
        self.assertIn("docs/lines.md.rej", out)
        self.assertNotIn("docs/free.md", out)
        (self.root / "docs/left.md").unlink()
        self.assertIn("docs/lines.md.rej", self.refused("save"))
        (self.root / "docs/lines.md.rej").unlink()
        self.assertIn(self.names(2), self.done("save"))

    # /operations/save-patch/saved
    # /operations/close-patch/closed
    def test_the_specification_is_restored_with_uncommitted_edits(self):
        self.three()
        self.unsaved()
        self.write(".gitignore", "docs/build/\n*.rej\n")
        self.write("docs/build/out.txt", "ignored\n")
        for name in ("docs/\xe9t\xe9.md", "docs/two words.md", 'docs/quo"te.md'):
            self.write(name, "# Before\n")
        before, index = self.files(), self.index()
        for command in ("close", "save"):
            with self.subTest(command=command):
                self.done("open", "labels", "2")
                for name in ("docs/\xe9t\xe9.md", "docs/two words.md", 'docs/quo"te.md'):
                    self.write(name, "# Edited\n")
                    self.write(name.replace(".md", " added.md"), "# Added\n")
                self.write("docs/\xe0/\xe9.md", "# Added\n")
                self.git("add", "-A", "docs")
                self.done(command)
                self.assertEqual(self.files(), before)
                self.assertEqual(self.index(), index)
                self.refused("close")
        self.done("open", "labels", "2")   # the patch now adds such names
        self.assertEqual(self.read("docs/\xe0/\xe9.md"), "# Added\n")
        self.done("close")
        self.assertEqual(self.files(), before)

    # /operations/close-patch/closed
    # /operations/open-patch/opened
    def test_a_file_to_resolve_that_git_ignores(self):
        image = b"\x89PNG\0one" * 9
        self.write(".gitignore", "*.rej\n")
        (self.root / "docs/image.png").write_bytes(image)
        self.commit()
        self.patch(1, lambda: (self.root / "docs/image.png").write_bytes(image + b"\0patch"))
        (self.root / "docs/image.png").write_bytes(b"\x89PNG\0two" * 9)
        before = self.files()
        self.done("open", "labels")
        self.assertTrue([f for f in self.files() if f.endswith(".rej")])
        self.assertIn(".rej", self.refused("save"))
        self.write("docs/edit.md", "# Edit\n")
        edited = self.files()
        command = self.recovery(self.done("close"))
        self.assertEqual(self.files(), before)
        self.recover(command, edited, "labels")

    # /operations/save-patch/saved
    # /operations/close-patch/closed
    def test_the_contents_recorded_survive_git_gc(self):
        self.three()
        self.unsaved()
        before = self.files()
        for command in ("close", "save"):
            with self.subTest(command=command):
                self.done("open", "labels", "2")
                self.write("docs/edit.md", "# Edit\n")
                edited = self.files()
                self.git("reset", "-q", "--", "docs")   # the index keeps nothing either
                self.git("gc", "-q", "--prune=now")
                out = self.done(command)
                self.assertEqual(self.files(), before)
                if command == "close":
                    self.recover(self.recovery(out), edited, "labels", "2")
                    self.done("close")
        self.done("open", "labels", "2")
        self.assertEqual(self.files(), edited)

    # /operations/save-patch/saved
    # /model/patch/difference
    # /api/save-patch/saved
    def test_the_patch_holds_every_edit(self):
        self.write("docs/old.md", "# Old\n")
        self.write("docs/moved.md", LINES)
        self.commit()
        before = self.files()
        self.done("open", "labels")
        self.line(2, "Patch.")
        (self.root / "docs/image.png").write_bytes(bytes(range(256)))
        self.write("docs/empty.md", "")
        self.write("docs/\xe9t\xe9.md", "no end of line")
        (self.root / "docs/old.md").unlink()
        (self.root / "docs/moved.md").rename(self.root / "docs/renamed.md")
        edited = self.files()
        self.assertIn(self.names(1), self.done("save"))
        self.assertEqual(self.files(), before)
        self.git("apply", self.names(1))
        self.assertEqual(self.files(), edited)

    # /operations/open-patch/opened
    # /operations/save-patch/saved
    # /operations/close-patch/closed
    def test_the_specification_has_no_file_yet(self):
        self.write(".dev43.toml", 'specification = "docs"\n')
        shutil.rmtree(self.root / "docs")
        self.commit()
        self.done("open", "labels")
        self.write(self.lines, LINES)
        self.done("save")
        self.assertEqual(self.files(), {})
        self.done("open", "labels")
        self.assertEqual(self.files(), {self.lines: LINES.encode()})
        (self.root / self.lines).unlink()
        self.done("close")
        self.assertEqual(self.files(), {})
        self.assertEqual(self.index(), ("", ""))

    # /operations/save-patch/saved
    # /model/patch/difference
    # /api/save-patch/saved
    def test_a_patch_without_edits_is_removed(self):
        self.three()
        self.done("open", "labels", "5")
        self.assertIn(self.names(5), self.done("save"))
        self.assertFalse((self.root / self.names(5)).exists())   # not created
        self.done("open", "labels", "3")
        kept = self.done("save")
        self.assertTrue((self.root / self.names(3)).exists())
        self.done("open", "labels", "3")
        self.line(10, "Line 10.")
        (self.root / "docs/new3.md").unlink()
        removed = self.done("save")
        self.assertFalse((self.root / self.names(3)).exists())
        self.assertIn(self.names(3), removed)
        self.assertNotEqual(removed, kept)   # it says that the patch is removed
        self.assertEqual({p.name for p in (self.root / self.folder).iterdir()},
                         {"BACKLOG.md", "1.patch", "2.patch"})

    # /operations/save-patch/saved
    # /model/patch/rebased
    # /api/save-patch/saved
    def test_the_later_patches_follow_the_edits(self):
        self.three()
        before, first = self.files(), self.read(self.names(1))
        self.done("open", "labels", "2")
        self.line(8, "Patch 2 too.")   # in the context of patch 3
        self.write("docs/new3.md", "# New 3\n")   # part of what patch 3 does
        out = self.done("save")
        self.assertNotIn(self.names(3), out)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.read(self.names(1)), first)
        for n in (1, 2, 3):   # each applies as it is, over those before it
            self.git("apply", self.names(n))
        self.assertEqual(self.read(self.lines), LINES.replace("Line 2.", "Patch 1.").replace(
            "Line 6.", "Patch 2.").replace("Line 8.", "Patch 2 too.").replace("Line 10.", "Patch 3."))
        self.assertNotIn("new3.md", self.read(self.names(3)))

    # /operations/save-patch/saved
    # /model/patch/rebased
    # /api/save-patch/saved
    def test_a_later_patch_left_without_a_change_is_removed(self):
        self.three()
        self.done("open", "labels", "1")
        self.line(6, "Patch 2.")
        self.write("docs/new2.md", "# New 2\n")
        out = self.done("save")
        self.assertIn(self.names(2), out)
        self.assertNotIn(self.names(3), out)
        self.assertFalse((self.root / self.names(2)).exists())
        self.done("open", "labels", "3")
        self.assertEqual(self.read(self.lines), LINES.replace("Line 2.", "Patch 1.").replace(
            "Line 6.", "Patch 2.").replace("Line 10.", "Patch 3."))

    # /operations/save-patch/saved
    # /model/patch/rebased
    # /model/specification/clashing
    # /api/save-patch/saved
    # /api/general/exit
    def test_a_later_patch_that_clashes_is_kept_as_it_is(self):
        self.three()
        self.patch(4, lambda: self.write("docs/new4.md", "# New 4\n"))
        before = self.files()
        old = {n: self.read(self.names(n)) for n in (2, 3, 4)}
        self.done("open", "labels", "1")
        self.line(8, "Patch 1 too.")   # in the context of patches 2 and 3
        self.line(10, "Clash.")        # where patch 3 changes
        self.write("docs/new3.md", "# Clash\n")
        out = self.done("save")
        self.assertIn(self.names(3), out)
        self.assertNotIn(self.names(2), out)
        self.assertNotIn(self.names(4), out)
        self.assertEqual(self.files(), before)   # new3.md included
        self.assertNotEqual(self.read(self.names(2)), old[2])
        self.assertEqual(self.read(self.names(3)), old[3])
        self.assertEqual(self.read(self.names(4)), old[4])
        for n in (1, 2):
            self.git("apply", self.names(n))
        self.assertIn("Patch 2.", self.read(self.lines))


class ClosePatch(PatchEditing):

    # /operations/close-patch/closed
    # /api/close-patch/closed
    def test_the_edits_discarded(self):
        self.three()
        self.unsaved()
        before = self.everything()
        self.done("open", "labels", "2")
        out = self.done("close")
        self.assertIn(self.names(2), out)
        self.assertIsNone(self.recovery(out))   # as it was opened
        self.assertEqual(self.everything(), before)
        self.done("open", "labels", "2")
        self.write(self.lines, LINES)
        for n in (1, 2):
            (self.root / f"docs/new{n}.md").unlink()
        self.assertIsNone(self.recovery(self.done("close")))   # as before the opening
        self.assertEqual(self.everything(), before)
        self.done("open", "labels", "2")
        self.line(12, "Edited.")
        (self.root / "docs/\xe9t\xe9.png").write_bytes(bytes(range(256)))
        edited = self.files()
        out = self.done("close")
        self.assertIn(self.names(2), out)
        self.assertEqual(self.everything(), before)
        self.recover(self.recovery(out), edited, "labels", "2")


# A `git` that stops the script at its call number STOP_AT: it kills the
# script, or fails from then on.
STOPPING_GIT = """#!/bin/sh
echo >> "$STOP_CALLS"
if [ "$(wc -l < "$STOP_CALLS")" -ge "$STOP_AT" ]; then
    [ "$STOP_BY" = kill ] && kill -9 $PPID
    exit 128
fi
exec "$STOP_GIT" "$@"
"""


class StoppedCommand(PatchEditing):
    """A command killed at each of its calls to git in turn, or for which git
    fails from one of its calls on."""

    def setUp(self):
        super().setUp()
        self.three()
        self.unsaved()
        self.before = self.everything()
        self.tools = tempfile.TemporaryDirectory(prefix="dev43-test-git-")
        self.addCleanup(self.tools.cleanup)
        git = Path(self.tools.name) / "git"
        git.write_text(STOPPING_GIT, encoding="utf-8")
        git.chmod(0o755)

    def stops(self, command, by):
        """Stops the command at each call, or at one in 3; yields its number and
        the output, then puts the project back as it was. The last run, complete,
        is not given."""
        saved = Path(self.tools.name) / "saved"
        shutil.copytree(self.top, saved, symlinks=True)
        calls = Path(self.tools.name) / "calls"
        for at in itertools.count(1, 1 if by == "kill" else 3):   # the suite has a budget
            calls.write_text("")
            out = self.run_check(*command, env=os.environ | {
                "PATH": f"{self.tools.name}{os.pathsep}{os.environ['PATH']}", "STOP_BY": by,
                "TMPDIR": self.tools.name,   # a killed script leaves its files there
                "STOP_AT": str(at), "STOP_CALLS": str(calls), "STOP_GIT": shutil.which("git")})
            if len(calls.read_text()) < at:
                self.assertEqual(out.returncode, 0, out.stderr)
                self.assertGreater(at, 2)
                return
            yield at, out
            shutil.rmtree(self.top)
            shutil.copytree(saved, self.top, symlinks=True)

    def close(self):
        """Closes after a stop; returns its stdout, None when no patch is open."""
        self.git("prune", "--expire=now")   # what `git gc` does in time
        out = self.run_check("close")
        self.assertEqual(self.files(), self.before[0])
        self.assertEqual(self.index(), self.before[1])
        if out.returncode == 0:
            self.assertIn(self.names(2), out.stdout)
            return out.stdout
        return None

    def open_stopped(self, by):
        self.done("open", "labels", "2")
        opened = self.everything()
        usual = self.refused("open", "labels", "2").lower()
        self.done("close")
        halfway = 0
        for at, out in self.stops(["open", "labels", "2"], by):
            with self.subTest(at=at):
                now = self.everything()
                if now not in (self.before, opened):
                    halfway += 1
                    self.assertIn("close", self.refused("save").lower())
                    refusal = self.refused("open", "labels", "2").lower()
                    self.assertIn("labels", refusal)
                    self.assertIn("close", refusal)
                    self.assertNotEqual(refusal, usual)   # saving is not offered
                closed = self.close()
                if now not in (self.before, opened) and now[0] != self.before[0]:
                    self.assertIsNotNone(self.recovery(closed or ""))
                self.assertEqual(self.everything(), self.before)
                if now != self.before:
                    self.assertIsNotNone(closed)
        if by == "kill":
            self.assertGreater(halfway, 0)

    # /protocols/restoring-the-specification/open-stopped
    # /operations/save-patch/stopped
    # /api/save-patch/stopped
    # /operations/open-patch/already-open
    # /api/open-patch/already-open
    # /operations/close-patch/closed
    # /api/close-patch/closed
    def test_an_opening_is_killed(self):
        self.open_stopped("kill")

    # /protocols/restoring-the-specification/open-stopped
    # /operations/save-patch/stopped
    # /api/save-patch/stopped
    # /operations/open-patch/already-open
    # /api/open-patch/already-open
    # /operations/close-patch/closed
    # /api/close-patch/closed
    def test_git_fails_during_an_opening(self):
        self.open_stopped("fail")

    def edit_patch(self):
        """Opens patch 2, and edits it where patch 3 is to be rebased."""
        self.done("open", "labels", "2")
        self.line(8, "Edited.")
        self.write("docs/edit.md", "# Edit\n")
        return self.files()

    def ending_stopped(self, command, by):
        edited = self.edit_patch()
        whole = self.everything()
        halfway = 0
        for at, out in self.stops([command], by):
            with self.subTest(at=at):
                now = self.everything()
                if now[:2] != whole[:2] and now[:2] != self.before[:2]:
                    halfway += 1
                    self.assertIn("close", self.refused("save").lower())
                closed = self.close()
                if closed is None:   # it was stopped after its end
                    if command == "close":
                        self.assertIsNotNone(self.recovery(out.stdout))
                    else:
                        self.assertNotEqual(self.files("docs_future"), self.before[2])
                else:
                    self.recover(self.recovery(closed), edited, "labels", "2")
        if by == "kill":
            self.assertGreater(halfway, 0)

    # /protocols/restoring-the-specification/save-stopped
    # /operations/save-patch/stopped
    def test_a_save_is_killed(self):
        self.ending_stopped("save", "kill")

    # /protocols/restoring-the-specification/save-stopped
    def test_git_fails_during_a_save(self):
        self.ending_stopped("save", "fail")

    # /protocols/restoring-the-specification/close-stopped
    # /operations/close-patch/closed
    def test_a_closing_is_killed(self):
        self.ending_stopped("close", "kill")

    # /protocols/restoring-the-specification/close-stopped
    def test_git_fails_during_a_closing(self):
        self.ending_stopped("close", "fail")


class PatchScenarios(PatchEditing):

    # /scenarios/repairing-a-patch-during-another-increment
    def test_repairing_a_patch_during_another_increment(self):
        self.write("docs_future/tags/BACKLOG.md", BACKLOG)
        for n, text in (("1", "First."), ("2", "Second.")):
            self.done("open", "tags", n)
            self.line(5, text)
            self.done("save")
        self.commit()
        mine = LINES.replace("Line 5.", "Mine.")
        self.write(self.lines, mine)
        before, status = self.files(), self.git("status", "--porcelain", "--", "docs")
        first, second = "docs_future/tags/1.patch", "docs_future/tags/2.patch"

        self.assertIn(first, self.done("open", "tags"))
        self.assertIn(self.lines, self.refused("save"))
        self.write(self.lines, LINES.replace("Line 5.", "First, resolved."))
        self.assertIn(second, self.done("save"))

        self.assertIn(second, self.done("open", "tags", "2"))
        self.assertIn(self.lines, self.refused("save"))
        self.write(self.lines, LINES.replace("Line 5.", "Second, resolved."))
        self.assertNotIn(first, self.done("save"))

        self.assertIn(second, self.done("open", "tags", "2"))
        self.assertEqual(self.read(self.lines), LINES.replace("Line 5.", "Second, resolved."))
        self.done("close")
        self.assertEqual(self.files(), before)
        self.assertEqual(self.git("status", "--porcelain", "--", "docs"), status)
        self.assertEqual(self.git("diff", "--cached"), "")


class Config(Project):
    config = ""

    def test_empty_config_keeps_the_default(self):
        self.assertIn("All checks pass.", self.check("spec"))

    def test_bad_config(self):
        for text in ('spec = "x"\n', 'specification = "../x"\n', 'specification = "/x"\n',
                     'specification = "."\n', 'specification = 3\n',
                     'specification = "a"\nfuture = "a/b"\n', "specification = \n"):
            self.write(".dev43.toml", text)
            self.check("spec", code=1)


TASKS_MODEL = """# Tasks: model

## Tasks

State:
- `tasks: set of /tasks/model/task`

## Task

Something to do.

Entity:
- `title: /tasks/model/title`
- `owner: /users/model/user`

Invariants:
- [owned] A task is `open(task)` or done.

Definitions:
- [open] `open(task: /tasks/model/task): boolean`: `task` is not done.

## Title

Subset of:
- `string`

Invariants:
- [form] 1 to 80 characters.
"""
USERS_MODEL = """# Users: model

## Users

State:
- `users: set of /users/model/user`

## User

Entity:
- `name: string`
"""


class Model(Project):
    """model.md, the definitions, the dependencies and the groups."""

    def setUp(self):
        super().setUp()
        self.domain("tasks", "users")
        self.write("docs/tasks/model.md", TASKS_MODEL)
        self.domain("users")
        self.write("docs/users/model.md", USERS_MODEL)

    def findings(self, rel, text):
        self.write(rel, text)
        return self.check("spec", code=1)

    def test_a_model_in_its_shapes_passes(self):
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_type_resolves(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("/tasks/model/title", "/tasks/model/name"))
        self.assertIn("[paths]", out)
        self.assertIn("/tasks/model/name does not resolve", out)

    def test_a_type_names_a_declared_domain(self):
        self.domain("tasks")
        self.assertIn("/tasks does not declare /users", self.check("spec", code=1))

    def test_a_type_is_a_section_of_a_model(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("/tasks/model/title", "/tasks/operations/add"))
        self.assertIn("is no section of a model.md", out)

    def test_a_tag_is_in_a_list_of_invariants_or_definitions(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace(
            "- `title: /tasks/model/title`", "- [title] `title: /tasks/model/title`"))
        self.assertIn("tag [title] outside the Invariants:, Definitions: and Statements: clauses", out)

    def test_the_clauses_keep_their_order(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL + "\n## Size\n\nInvariants:\n- [x] X.\n\nFields:\n- `x: string`\n")
        self.assertIn("Fields: comes before Invariants:", out)
        out = self.findings("docs/tasks/model.md", TASKS_MODEL + "\nInvariants:\n- [more] More.\n")
        self.assertIn("Invariants: twice in this section", out)
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("Subset of:", "Fields:\n- `x: string`\n\nSubset of:"))
        self.assertIn("Subset of: one of State, Fields, Entity, One of, Subset of per section, not with Fields:", out)

    def test_the_project_names_a_state(self):
        self.write("docs/users/model.md", USERS_MODEL.replace("## Users", "## People"))
        self.assertIn("All checks pass.", self.check("spec"))
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("## Tasks", "## People"))
        self.assertIn("the state /tasks/model/people has the name of /users/model/people", out)

    def test_a_state_may_come_after_a_type(self):
        head, state, rest = USERS_MODEL.partition("## Users\n\nState:\n- `users: set of /users/model/user`\n\n")
        self.write("docs/users/model.md", head + rest + "\n" + state.rstrip() + "\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_states_of_a_folder(self):
        head, users, user = USERS_MODEL.partition("## Users\n\nState:\n- `users: set of /users/model/user`\n\n")
        (self.root / "docs/users/model.md").unlink()
        self.map("users/_model", "users", "user")
        self.write("docs/users/_model/user.md", "# Users: User\n" + user.split("## User\n")[1])
        self.assertIn("/users/model: a domain has a section with State:", self.check("spec", code=1))
        self.write("docs/users/_model/users.md", "# Users: Users\n" + users.split("## Users\n")[1].rstrip() + "\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_state_is_always_written(self):
        title = "## Title\n\nSubset of:\n- `string`\n"
        self.domain("notes")
        for text in ("", "Only titles.\n\n", "## Notes\n\nOnly titles.\n\n",
                     "## Notes\n\nStores nothing.\n\nState:\n- `count: integer`\n\n"):
            self.assertIn("[model] docs/notes/model.md", self.findings("docs/notes/model.md", f"# Notes: model\n\n{text}{title}"))
        self.write("docs/notes/model.md", f"# Notes: model\n\n## Notes\n\nStores nothing.\n\n{title}")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_an_entity_is_held_in_the_state(self):
        out = self.findings("docs/users/model.md", USERS_MODEL.replace(
            "- `users: set of /users/model/user`", "- `count: integer`"))
        self.assertIn("entity /users/model/user is held in no field of a state", out)

    def test_an_entity_is_held_by_a_field(self):
        for field in ("map from /users/model/user to integer", "integer`, for each `/users/model/user"):
            out = self.findings("docs/users/model.md", USERS_MODEL.replace("set of /users/model/user", field))
            self.assertIn("entity /users/model/user is held in no field of a state", out)
        for field in ("map from string to /users/model/user", "optional /users/model/user"):
            self.write("docs/users/model.md", USERS_MODEL.replace("set of /users/model/user", field))
            self.assertIn("All checks pass.", self.check("spec"))

    def test_a_type_has_a_shape(self):
        out = self.findings("docs/users/model.md", USERS_MODEL + "\n## Role\n\nWhat a user may do.\n")
        self.assertIn("/users/model/role has no shape: one of State:, Fields:, Entity:, One of:, Subset of:", out)

    def test_a_type_follows_the_grammar(self):
        for good in ("optional set of string", "map from date to list of integer", "one of on, off",
                     "map from one of a, b to optional time"):
            self.write("docs/users/model.md", USERS_MODEL.replace("name: string", f"name: {good}"))
            self.assertIn("All checks pass.", self.check("spec"))
        for bad in ("text", "set of", "map from date", "one of on or off", "string, integer"):
            out = self.findings("docs/users/model.md", USERS_MODEL.replace("name: string", f"name: {bad}"))
            self.assertIn(f"`{bad}` is no type", out)

    def test_the_items_of_a_shape(self):
        for bad in ("- The name.", "- `name`, a string.", "- `name: string` of the user."):
            out = self.findings("docs/users/model.md", USERS_MODEL.replace("- `name: string`", bad))
            self.assertIn("an item of Entity: is `<field>: <type>`", out)
        self.write("docs/users/model.md", USERS_MODEL.replace("- `name: string`", "- `name: optional\n  string`, their\n  name."))
        self.assertIn("All checks pass.", self.check("spec"))
        role = USERS_MODEL + "\n## Role\n\nOne of:\n- `admin`\n- `guest: date`, until then.\n"
        self.write("docs/users/model.md", role)
        self.assertIn("All checks pass.", self.check("spec"))
        out = self.findings("docs/users/model.md", role.replace("`admin`", "admin"))
        self.assertIn("an item of One of: is `<variant>` or `<variant>: <type>`", out)

    def test_a_subset_names_one_type(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("- `string`", "- text"))
        self.assertIn("an item of Subset of: is a type in backticks", out)
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("- `string`", "- `string`\n- `integer`"))
        self.assertIn("Subset of: names one type", out)

    def test_an_invariant_has_a_tag(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("- [form] 1 to", "- 1 to"))
        self.assertIn("an invariant without a tag", out)

    def test_a_call_names_a_definition_in_reach(self):
        out = self.findings("docs/users/model.md", USERS_MODEL + "\nInvariants:\n- [named] Every user is `open(user)`.\n")
        self.assertIn("`open(...)` calls no definition of /users", out)
        self.write("docs/users/model.md", USERS_MODEL)
        self.write("docs/security.md", "# App: security\n\nAssets:\n- Tasks: the tasks.\n\n## Page\n\n"
                   "Exposes:\n- The tasks, for anyone.\n\nThreats:\n- [!x] Reads a task `open(task)`.\n  - Accepted: it.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_call_gives_each_argument(self):
        for call, count in (("open()", 0), ("open(task, now)", 2)):
            out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("`open(task)`", f"`{call}`"))
            self.assertIn(f"`open` takes 1 argument(s), not {count}", out)

    def test_a_call_among_the_arguments_or_before_a_field(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("`open(task)`", "`open(last(a, b))`"))
        self.assertIn("`last(...)` calls no definition", out)
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("`open(task)`", "`last(a).task`"))
        self.assertIn("`last(...)` calls no definition", out)
        self.write("docs/tasks/model.md", TASKS_MODEL.replace("`open(task)`", "`open(\"a, (b\")`"))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_other_code_is_no_call(self):
        self.write("docs/tasks/model.md", TASKS_MODEL.replace(
            "`open(task)`", "`todo add (x)`, `POST /x(y)` or `open(`"))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_definition_starts_with_its_signature(self):
        signature = "`open(task: /tasks/model/task): boolean`"
        for wrong in ("A task is open", "`open`", "`open(task): boolean`", "`open(task: /tasks/model/task)`"):
            out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace(signature, wrong))
            self.assertIn("a definition is `[<tag>]`, then its signature", out)

    def test_a_signature_may_wrap_and_list_variants(self):
        self.write("docs/tasks/model.md", TASKS_MODEL.replace("`open(task)`", "`open(task,\n  up)`").replace(
            "`open(task: /tasks/model/task): boolean`",
            "`open(task: /tasks/model/task,\n  way: one of up, down): boolean`"))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_signature_may_take_one_line_per_argument(self):
        self.write("docs/tasks/model.md", TASKS_MODEL.replace("`open(task)`", "`open(task, up)`").replace(
            "`open(task: /tasks/model/task): boolean`",
            "`open(\n      task: /tasks/model/task,\n      way: one of up, down\n  ): boolean`"))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_definition_without_argument(self):
        self.write("docs/tasks/model.md", TASKS_MODEL.replace("`open(task)`", "`open()`").replace(
            "`open(task: /tasks/model/task): boolean`", "`open(): boolean`"))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_tag_is_the_name(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("- [open] `", "- [opened] `"))
        self.assertIn("[opened] defines `open`", out)

    def test_the_types_of_a_signature_resolve(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace(
            "open(task: /tasks/model/task)", "open(task: /tasks/model/tusk)"))
        self.assertIn("/tasks/model/tusk does not resolve", out)

    def test_a_name_is_unique_in_reach(self):
        again = "- [open] `open(title: string): boolean`: more.\n"
        out = self.findings("docs/tasks/model.md", TASKS_MODEL + "\nDefinitions:\n" + again)
        self.assertIn("`open` is defined twice in /tasks", out)
        self.write("docs/tasks/model.md", TASKS_MODEL)
        out = self.findings("docs/users/model.md", USERS_MODEL + "\nDefinitions:\n" + again)
        self.assertIn("`open` is also defined in /users, which /tasks depends on", out)

    def test_a_call_at_the_top_level_is_not_ambiguous(self):
        self.domain("notes")
        self.write("docs/notes/model.md", "# Notes: model\n\n## Notes\n\nStores nothing.\n\n## Note\n\nSubset of:\n- `string`\n\n"
                   "Definitions:\n- [open] `open(note: /notes/model/note): boolean`: not empty.\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/security.md", "# App: security\n\nAssets:\n- Tasks: the tasks.\n\n## Page\n\n"
                   "Exposes:\n- The tasks, for anyone.\n\nThreats:\n- [!x] Reads a task `open(task)`.\n  - Accepted: it.\n")
        self.assertIn("`open(...)` is ambiguous", self.check("spec", code=1))

    def test_no_name_is_in_bold(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("`open(task)`", "**open**"))
        self.assertIn("**open**: no name is in bold", out)

    def test_no_domain_depends_on_the_top_level(self):
        self.write("docs/model.md", "# App: model\n\n## Shared\n\nSubset of:\n- `string`\n")
        out = self.findings("docs/users/model.md", USERS_MODEL + "- `nick: /model/shared`\n")
        self.assertIn("/model/shared: no domain depends on the top level", out)

    def test_the_top_level_depends_on_every_domain(self):
        self.write("docs/scenarios.md", "# App: scenarios\n\n## One\n\nStart:\n- About /users/model/user.\n\n"
                   "Steps:\n1. Nothing.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_boundary_is_in_the_path(self):
        self.write("docs/security.md", "# App: security\n\nAssets:\n- Tasks: the tasks.\n\n## The page\n\n"
                   "Exposes:\n- The tasks, for anyone.\n\nThreats:\n- [read] Reads.\n  - Mitigated: no.\n    - /operations/add\n")
        scenario = "# App: scenarios\n\n## One\n\nPlays:\n- {}\n\nStart:\n- Empty.\n\nSteps:\n1. Read.\n"
        self.write("docs/scenarios.md", scenario.format("/security/the-page/read"))
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/scenarios.md", scenario.format("/security/read"))
        self.assertIn("/security/read does not resolve", self.check("spec", code=1))


ACCOUNTS_OPS = """# Accounts: operations

## Delete account

Inputs:
- `session: optional string`

Cases:
1. [unauthenticated] When `session` is no session.
2. [deleted] Otherwise:
   - Effect: the user is deleted.
   - Result: `farewell: string`, any text.
"""
BOARDS_OPS = """# Boards: operations

## Rename

Inputs:
- `session: optional string`
- `id: string`
- `title: string`

Cases:
1. [unauthenticated] When `session` is no session.
2. [unknown] When no item has `id`.
3. [owner]
   - When any of:
     - the item is not the user's;
     - the item is archived.
4. [renamed] Otherwise:
   - Effect: the item has `title`.
   - Result: `title: string`, `title`.

## Delete account

Refines:
- /accounts/operations/delete-account

Inputs:
- `session: optional string`

Cases:
1. [unauthenticated] /accounts/operations/delete-account/unauthenticated applies.
2. [deleted] /accounts/operations/delete-account/deleted applies, and:
   - Effect: the user's items are deleted.

## Count

Cases:
- [count] Result: `count: integer`, the number of items.
"""


REACH_API = """# App: api

Default answers:
- [unauthenticated] 401.

## Rename

Call:
- `PATCH /items/<id>`

Runs:
- /boards/operations/rename

Answers:
- [unknown] 404.
- [owner] 403.
- [renamed] 200.

## Add

Call:
- `POST /tasks`

Runs:
- /operations/add

Answers:
- [adds] 201.
"""


class Operations(Project):
    """The cases of operations.md, the refinements and [reach]."""

    def setUp(self):
        super().setUp()
        self.domain("accounts")
        self.write("docs/accounts/operations.md", ACCOUNTS_OPS)
        self.domain("boards", "accounts")
        self.write("docs/boards/operations.md", BOARDS_OPS)

    def boards(self, old, new, code=1):
        self.assertIn(old, BOARDS_OPS)
        self.write("docs/boards/operations.md", BOARDS_OPS.replace(old, new))
        return self.check("spec", code=code)

    def test_the_operations_in_their_form_pass(self):
        self.assertIn("All checks pass.", self.check("spec"))

    def test_an_operation_has_cases(self):
        self.assertIn("/boards/operations/count has no Cases:",
                      self.boards("Cases:\n- [count]", "- [count]"))

    def test_otherwise_is_optional_and_only_last(self):
        self.assertIn("All checks pass.",
                      self.boards("4. [renamed] Otherwise:", "4. [renamed] When `title` is new:", code=0))
        self.assertIn("/boards/operations/rename/unknown: Otherwise is the last case",
                      self.boards("2. [unknown] When no item has `id`.", "2. [unknown] Otherwise."))

    def test_a_single_case_is_unnumbered_with_or_without_a_guard(self):
        count = "- [count] Result: `count: integer`, the number of items.\n"
        result = "  - Result: `count: integer`, the number of items.\n"
        self.assertIn("All checks pass.",
                      self.boards(count, "- [count] When there are items:\n" + result, code=0))
        self.assertIn("All checks pass.",
                      self.boards(count, "- [count]\n  - When any of:\n    - an item is new;\n"
                                  "    - an item is old.\n" + result, code=0))
        self.assertIn("/boards/operations/count/count: the guard ends with ':'",
                      self.boards(count, "- [count] When there are items.\n" + result))
        self.assertIn("/boards/operations/count: Otherwise follows other cases",
                      self.boards(count, "- [count] Otherwise:\n" + result))
        self.assertIn("/boards/operations/count/count: Effect: and Result: are items under the guard",
                      self.boards("- [count] Result:", "- [count] When there are items. Result:"))
        self.assertIn("several cases are numbered",
                      self.boards("- [count] Result: `count: integer`, the number of items.\n",
                                  "- [count] When there are items.\n- [none] Otherwise.\n"))

    def test_a_guard_ends_with_a_colon_when_items_follow(self):
        self.assertIn("/boards/operations/rename/unknown: the guard ends with '.'",
                      self.boards("When no item has `id`.", "When no item has `id`:"))
        self.assertIn("/boards/operations/rename/renamed: the guard ends with ':'",
                      self.boards("4. [renamed] Otherwise:", "4. [renamed] Otherwise."))

    def test_a_compound_guard_is_the_first_item(self):
        self.assertIn("/boards/operations/rename/owner: its first item is - When all of:",
                      self.boards("   - When any of:", "   - When some of:"))

    def test_a_refinement_lists_every_case_in_order(self):
        one = "1. [unauthenticated] /accounts/operations/delete-account/unauthenticated applies.\n"
        two = ("2. [deleted] /accounts/operations/delete-account/deleted applies, and:\n"
               "   - Effect: the user's items are deleted.\n")
        self.assertIn("/boards/operations/delete-account does not list "
                      "/accounts/operations/delete-account/unauthenticated, in order", self.boards(one, ""))
        self.assertIn("/boards/operations/delete-account does not list "
                      "/accounts/operations/delete-account/deleted, in order", self.boards(two, ""))
        self.assertIn("in order", self.boards(one + two, two.replace("2.", "1.") + one.replace("1.", "2.")))

    def test_a_listed_case_keeps_its_tag(self):
        self.assertIn("/accounts/operations/delete-account/deleted keeps its tag [deleted]",
                      self.boards("2. [deleted] /accounts/", "2. [gone] /accounts/"))

    def test_a_refinement_has_the_name_of_the_operation_it_refines(self):
        self.assertIn("/boards/operations/leave: a refinement has the name of the operation it refines, "
                      "Delete account", self.boards("## Delete account", "## Leave"))

    def test_a_refinement_is_in_a_dependent_domain(self):
        message = "Refines: {} is not an operation of a domain it depends on"
        self.assertIn(message.format("/boards/operations/count"),
                      self.boards("- /accounts/operations/delete-account", "- /boards/operations/count"))
        self.write("docs/boards/operations.md", BOARDS_OPS)
        self.domain("boards")
        self.assertIn(message.format("/accounts/operations/delete-account"), self.check("spec", code=1))

    def test_a_refinement_adds_no_case(self):
        self.assertIn("/boards/operations/delete-account: a refinement adds no case, not [kept]",
                      self.boards("   - Effect: the user's items are deleted.\n",
                                  "   - Effect: the user's items are deleted.\n3. [kept] Otherwise.\n"))

    def test_a_refinement_names_the_same_inputs(self):
        inputs = "- /accounts/operations/delete-account\n\nInputs:\n- `session: optional string`\n"
        self.assertIn("a refinement adds no input, not force",
                      self.boards(inputs, inputs + "- `force: boolean`\n"))
        self.assertIn("/boards/operations/delete-account does not name the input session of "
                      "/accounts/operations/delete-account",
                      self.boards(inputs, "- /accounts/operations/delete-account\n"))

    def test_a_refinement_narrows_a_result_and_adds_none(self):
        effect = "   - Effect: the user's items are deleted.\n"
        self.assertIn("All checks pass.",
                      self.boards(effect, effect + "   - Result: `farewell: string`, naming the items.\n", code=0))
        self.assertIn("/boards/operations/delete-account: a refinement adds no result, not count",
                      self.boards(effect, effect + "   - Result: `count: integer`, the items deleted.\n"))

    def test_an_interface_runs_a_refinement_by_the_path_it_refines(self):
        delete = "\n## Delete account\n\nCall:\n- `DELETE /account`\n\nRuns:\n- {}\n\nAnswers:\n- [deleted] 204.\n"
        self.write("docs/api.md", REACH_API + delete.format("/accounts/operations/delete-account"))
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/api.md", REACH_API + delete.format("/boards/operations/delete-account"))
        self.assertIn("/boards/operations/delete-account: a refinement runs by the path "
                      "it refines, /accounts/operations/delete-account", self.check("spec", code=1))

    def test_reach_is_a_notice(self):
        self.write("docs/api.md", REACH_API)
        out = self.check("spec")
        self.assertIn("Notice [reach]", out)
        self.assertIn("/boards/operations/count is run by no ui.md or api.md", out)
        for reached in ("rename", "delete-account"):
            self.assertNotIn(f"/boards/operations/{reached} is run by", out)
        self.assertNotIn("/accounts/operations/delete-account is run by", out)
        self.assertIn("All checks pass.", out)

    def test_an_effect_line_runs_an_operation(self):
        self.write("docs/api.md", REACH_API)
        self.boards("   - Effect: the item has `title`.",
                    "   - Effect: runs /boards/operations/count.", code=0)
        self.assertNotIn("Notice", self.check("spec"))

    def test_a_mark_does_not_break_a_case(self):
        self.boards("3. [owner]\n   - When any of:", "3. [owner]\n   <!-- @dev43:unsure -->\n   - When any of:", code=0)
        self.boards("When no item has `id`.", "When no item has `id`. <!-- @dev43:unsure -->", code=0)

    def test_a_run_is_an_item_of_effect(self):
        self.write("docs/api.md", REACH_API)
        self.boards("   - Effect: the item has `title`.",
                    "   - Effect:\n     - the item has `title`;\n     - runs /boards/operations/count.", code=0)
        self.assertNotIn("Notice", self.check("spec"))


IF_ACCOUNTS = """# Accounts: operations

## Clean up

Cases:
- [cleaned] Effect: the expired sessions are deleted.
"""
IF_BOARDS = """# Boards: operations

## Show board

Inputs:
- `visitor: string`
- `id: string`

Cases:
1. [unauthenticated] When `visitor` is signed out.
2. [unknown] When no board has `id`.
3. [shown] Otherwise:
   - Result: `board: string`, the board.

## Rename

Inputs:
- `visitor: string`
- `id: string`
- `title: string`

Cases:
1. [unauthenticated] When `visitor` is signed out.
2. [unknown] When no item has `id`.
3. [owner] When the item is not the user's.
4. [renamed] Otherwise:
   - Effect: the item has `title`.
"""
INITIAL_BOARDS = IF_BOARDS.replace("## Show board", "Initial state:\n- [!none] No board.\n\n## Show board")
UI_GENERAL = """Default inputs:
- `visitor`: the visitor of this browser, from /outbound/rate.

Default outcomes:
- [unauthenticated] Goes to the page Sign in.
"""
UI_BOARD = """## Page Board

Route:
- `/boards/<id>`

View:
1. [title] The board's title of the last ./show/shown; empty
   before it.
2. [items] Its items, in order.
   1. [item] An item: its title.
      1. [rename] Button "Rename".
3. [message] Initially hidden.
4. [dialog] Dialog Rename, closed.

### show

On:
- arrival
- close of ./dialog

Does:
- runs /boards/operations/show-board

Outcomes:
- [unknown]
  - ./message shows "This board no longer exists."
- [shown]
  - ./title and ./items show its result

Failure:
- [offline]
  - ./message shows "The board cannot be shown now."

### rename-click

On:
- click on a ./rename

Does:
- opens ./dialog with its item
"""
UI_RENAME = """## Dialog Rename

Given:
- `item: string`

View:
1. [title] Text field for a title; initially the item's title.
2. [message] Initially hidden.
3. [save] Button "Save".
4. [cancel] Button "Cancel".

### save-click

On:
- click on ./save

Does:
- runs /boards/operations/rename with `id` from `item`

Invalid:
- [title]
  - ./message shows "A title is not empty."

Outcomes:
- [unknown]
  - ./message shows "This item was deleted."
  - ./save disabled
- [owner]
  - ./message shows "This item is no longer yours."
  - ./save disabled
- [renamed]
  - closes

Failure:
- [offline]
  - ./message shows "Not saved, try again."

### cancel-click

On:
- click on ./cancel

Does:
- closes

### title-escape

On:
- escape on ./title

Does:
- ./title empty
"""
UI = "# App: ui\n\n" + UI_GENERAL + "\n" + UI_BOARD + "\n" + UI_RENAME
API = """# App: api

Default inputs:
- `visitor`: the visitor of the browser, by its session cookie.

Format:
- JSON in the bodies.

Invalid:
- [malformed] When an input is missing or not of its type: 422.

Default answers:
- [unauthenticated] 401, error `signed-out`.

## Rename

Call:
- `PATCH /api/items/<id>` with `{"title": "Groceries"}`

Runs:
- /boards/operations/rename

Answers:
- [unknown] 404, error `unknown`.
- [owner] 403, error `not-yours`.
- [renamed] 200.

## Clean up sessions

Trigger:
- [nightly] Every day at 03:00.

Runs:
- /accounts/operations/clean-up

Answers:
- [cleaned] Exit code 0.
"""
OUTBOUND = """# App: outbound

Default delivery:
- [!stop] A send not finished when the software stops is lost.

## Notice

After:
- /boards/operations/rename/renamed

Request:
- [message] Email to the owner of the item.

Answers:
- [sent] An answer 2xx.

Failure:
- [failed] Any other answer, or none within 10 s: dropped.

## Mirror

After:
- /boards/operations/rename/renamed
- /boards/operations/show-board/shown

Request:
- [mirror] PATCH `https://mirror.example.com/items/<id>`, with the item's title.

Answers:
- [unknown] Dropped.
- [owner] Dropped.
- [renamed] Sent.

Failure:
- [failed] Any other answer: retried 3 times, then dropped.

## Rate

For:
- `currency`: a string.

Request:
- [query] GET `https://rates.example.com/latest`, JSON.

Answers:
- [rate] An answer 200 with a rate: yields it, cached 1 h.

Failure:
- [failed] Any other answer, or none within 2 s: fails.
"""


UNSPECIFIED_OPS = """# App: operations

## Add

Inputs:
- `number: integer`

Cases:
1. [too-big] When `number` is above 999: unspecified.
2. [adds] Otherwise:
   - Effect: a new task.
"""
UNSPECIFIED_API = """# App: api

## Add

Call:
- `POST /tasks`

Runs:
- /operations/add

Answers:
- [too-big] Unspecified.
- [adds] 201.
"""


class Unspecified(Project):
    """A case left open in partial mode: its form, its mode, its coverage."""

    def setUp(self):
        super().setUp()
        self.write("docs/operations.md", UNSPECIFIED_OPS)
        self.write("docs/api.md", UNSPECIFIED_API)
        self.write("tests/test_add.py", TEST + "def test_api():  # /api/add/adds\n    pass\n")
        self.mode("partial")

    def mode(self, value):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", f"state\n\nDev43-Specification: {value}")

    def ops(self, old, new):
        self.assertIn(old, UNSPECIFIED_OPS)
        self.write("docs/operations.md", UNSPECIFIED_OPS.replace(old, new))

    def test_an_unspecified_case_in_partial_mode_passes(self):
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))

    def test_unspecified_only_in_partial_mode(self):
        self.mode("complete")
        self.assertIn("/operations/add/too-big: unspecified only in partial mode", self.check("spec", code=1))

    def test_without_trailer_the_mode_is_complete(self):
        self.git("commit", "-q", "--allow-empty", "-m", "no trailer")
        self.assertIn("All checks pass.", self.check("spec"))
        self.git("init", "-q", "fresh")   # no commit records the mode
        self.write("fresh/docs/operations.md", UNSPECIFIED_OPS)
        out = self.check("spec", cwd="fresh", code=1)
        self.assertIn("unspecified only in partial mode", out)

    def test_after_a_compound_guard_it_is_the_last_item(self):
        self.ops("1. [too-big] When `number` is above 999: unspecified.",
                 "1. [too-big]\n   - When any of:\n     - `number` is above 999;\n"
                 "     - `number` is negative.\n   - Unspecified.")
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))

    def test_an_unspecified_case_is_whole(self):
        self.ops("When `number` is above 999: unspecified.",
                 "When `number` is above 999:\n   - Unspecified.\n   - Result: `n: integer`, 0.")
        self.assertIn("/operations/add/too-big: an unspecified case has no Effect: or Result:",
                      self.check("spec", code=1))

    def test_no_test_cites_an_unspecified_case(self):
        self.write("tests/test_big.py", "def test_big():  # /operations/add/too-big\n    pass\n")
        self.assertIn("/operations/add/too-big is unspecified: no test cites it", self.check("tests", code=1))
        self.write("tests/test_big.py", "def test_big():  # /api/add/too-big\n    pass\n")
        self.assertIn("/api/add/too-big is unspecified: no test cites it", self.check("tests", code=1))

    def test_a_refinement_lists_it_and_adds_nothing(self):
        for domain, deps in (("base", ()), ("more", ("base",))):
            self.domain(domain, *deps)
        self.write("docs/base/operations.md", "# Base: operations\n\n## Grow\n\nCases:\n"
                   "1. [too-big] When it is above 999: unspecified.\n2. [grown] Otherwise:\n   - Effect: it grows.\n")
        more = ("# More: operations\n\n## Grow\n\nRefines:\n- /base/operations/grow\n\n"
                "Cases:\n1. [too-big] /base/operations/grow/too-big applies{}\n"
                "2. [grown] /base/operations/grow/grown applies.\n")
        self.ops("above 999", "above 999")
        self.write("docs/more/operations.md", more.format("."))
        self.write("tests/test_grow.py", "def test_grow():  # /more/operations/grow/grown\n    pass\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))
        self.write("docs/more/operations.md", more.format(", and:\n   - Effect: a log line."))
        self.assertIn("/more/operations/grow: /base/operations/grow/too-big is unspecified: applies. alone",
                      self.check("spec", code=1))
        self.write("docs/more/operations.md", more.format(".").replace(
            "1. [too-big] /base/operations/grow/too-big applies.\n", ""))
        self.assertIn("/more/operations/grow does not list /base/operations/grow/too-big", self.check("spec", code=1))


class Interfaces(Project):
    """ui.md, api.md and outbound.md: their sections, and one line per
    case run."""

    def setUp(self):
        super().setUp()
        self.domain("accounts")
        self.write("docs/accounts/operations.md", IF_ACCOUNTS)
        self.domain("boards", "accounts")
        self.write("docs/boards/operations.md", IF_BOARDS)
        self.write("docs/ui.md", UI)
        self.write("docs/api.md", API)
        self.write("docs/outbound.md", OUTBOUND)

    def ui(self, old, new, code=1):
        self.assertIn(old, UI)
        self.write("docs/ui.md", UI.replace(old, new))
        return self.check("spec", code=code)

    def api(self, old, new, code=1):
        self.assertIn(old, API)
        self.write("docs/api.md", API.replace(old, new))
        return self.check("spec", code=code)

    def test_the_interfaces_in_their_form_pass(self):
        self.assertIn("All checks pass.", self.check("spec"))

    def test_route_and_given_have_their_sections(self):
        self.assertIn("/ui/dialog-rename: Route: is only in a page",
                      self.ui("## Dialog Rename\n\n" + UI_RENAME.split("\n\n", 1)[1].split("\n\n")[0],
                              "## Dialog Rename\n\nRoute:\n- `/rename`"))
        self.assertIn("/ui/page-board: Given: is only in a dialog or a component",
                      self.ui("Route:\n- `/boards/<id>`", "Given:\n- `id: string`"))

    def test_raises_is_not_in_a_page(self):
        self.assertIn("/ui/page-board/rename-click: `raises` is only in a dialog or a component",
                      self.ui("click on a ./rename\n\nDoes:\n", "click on a ./rename\n\nDoes:\n- raises renamed\n"))

    def test_a_run_without_a_fetch_has_no_failure(self):
        self.assertIn("/ui/page-board/show: Failure: is for a call, or a run with a fetch",
                      self.ui(", from /outbound/rate.", "."))

    def test_with_gives_inputs_of_the_operation(self):
        runs = "Runs:\n- /boards/operations/rename\n"
        self.api(runs, runs + "\nWith:\n- `title`: the header `Title`.\n", code=0)
        self.assertIn("/api/rename: With: gives name, no input of /boards/operations/rename",
                      self.api(runs, runs + "\nWith:\n- `name`: the header `Name`.\n"))

    def test_the_refusals_of_a_call_are_numbered(self):
        one = "- [malformed] When an input is missing or not of its type: 422."
        two = "{}[malformed] When an input is missing: 422.\n{}[large] When the body is over 1 MB: 413."
        self.api(one, two.format("1. ", "2. "), code=0)
        self.assertIn("/api/general: Invalid: several items are numbered", self.api(one, two.format("- ", "- ")))

    def test_a_fetch_has_answers_that_yield_or_fail(self):
        answers = "Answers:\n- [rate] An answer 200 with a rate: yields it, cached 1 h.\n\n"
        self.assertIn(answers, OUTBOUND)
        self.write("docs/outbound.md", OUTBOUND.replace(answers, ""))
        self.assertIn("/outbound/rate: a fetch has Answers:", self.check("spec", code=1))
        for bad in ("An answer 2xx: yields it.", "An answer 2xx: fails.", "An answer 2xx: sent, cached 1 h."):
            self.write("docs/outbound.md", OUTBOUND.replace("An answer 2xx.", bad))
            self.assertIn("/outbound/notice: Answers: yields, fails and cached are only in a fetch",
                          self.check("spec", code=1))
        self.write("docs/outbound.md", OUTBOUND.replace("An answer 2xx.", "The send fails when the owner is gone."))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_an_outcome_has_a_path_under_its_event(self):
        self.write("tests/test_ui.py", "# /ui/dialog-rename/save-click\n"
                   "# /ui/page-board/show/offline\n# /ui/page-board/title\n")
        out = self.check("tests", code=1)
        self.assertNotIn("does not resolve", out)
        self.assertIn("/ui/dialog-rename/save-click/renamed has no test", out)
        self.write("docs/notes.md", "# Notes\n\nSee /ui/dialog-rename/save-click/gone.\n")
        self.assertIn("/ui/dialog-rename/save-click/gone does not resolve", self.check("spec", code=1))

    def test_an_outcome_is_unique_under_its_event(self):
        self.assertIn("tag [unknown] already used in this section",
                      self.ui("- [owner]\n", "- [unknown]\n"))

    def test_an_element_and_an_event_share_the_tags_of_their_section(self):
        self.assertIn("event save: already the tag of an element, a rule or an event of this section",
                      self.ui("### save-click", "### save"))

    def test_the_anonymous_section_has_the_segment_general(self):
        self.write("tests/test_ui.py", "# /ui/general/unauthenticated\n# /api/general/malformed\n")
        self.assertNotIn("does not resolve", self.check("tests", code=1))

    def test_each_case_of_a_run_has_its_line(self):
        self.assertIn("/ui/page-board/show/unknown is missing: each case of "
                      "/boards/operations/show-board",
                      self.ui("- [unknown]\n  - ./message shows \"This board no longer exists.\"\n", ""))
        self.assertIn("/ui/dialog-rename/save-click/owner is missing",
                      self.ui("- [owner]\n  - ./message shows \"This item is no longer yours.\"\n"
                              "  - ./save disabled\n", ""))

    def test_an_outcome_is_a_case(self):
        self.assertIn("/ui/dialog-rename/save-click/no-answer is no case of /boards/operations/rename",
                      self.ui("Failure:\n- [offline]\n  - ./message shows \"Not saved",
                              "- [no-answer]\n  - ./message shows \"Not saved"))
        self.assertIn("/ui/page-board/show/gone is no case of /boards/operations/show-board",
                      self.ui("- [shown]\n", "- [gone]\n  - closes\n- [shown]\n"))

    def test_a_run_replaces_an_outcome_of_the_anonymous_section(self):
        self.assertIn("All checks pass.",
                      self.ui("- [renamed]\n", "- [unauthenticated]\n  - closes\n- [renamed]\n", code=0))
        for same in ("- [unauthenticated] Goes to the page Sign in.\n",
                     "- [unauthenticated]\n  - Goes to the page Sign in.\n"):
            self.assertIn("/ui/dialog-rename/save-click/unauthenticated: the default already gives "
                          "this answer", self.ui("- [renamed]\n", same + "- [renamed]\n"))

    def test_the_anonymous_section_answers_an_inherited_case(self):
        self.write("docs/ui.md", UI.replace("Default outcomes:\n- [unauthenticated] Goes to the page Sign in.\n", ""))
        self.assertIn("/ui/page-board/show/unauthenticated is missing", self.check("spec", code=1))

    def test_an_event_says_its_trigger_then_what_it_does(self):
        cancel = "### cancel-click\n\nOn:\n- click on ./cancel\n\nDoes:\n- closes\n"
        for missing in ("On:\n- click on ./cancel\n\n", "Does:\n- closes\n"):
            self.assertIn("/ui/dialog-rename/cancel-click: an event has On:, its triggers, then Does:",
                          self.ui(cancel, cancel.replace(missing, "")))
        self.assertIn("On: comes before Does:",
                      self.ui(cancel, "### cancel-click\n\nDoes:\n- closes\n\nOn:\n- click on ./cancel\n"))
        self.assertIn("When: is no clause of an event of ui", self.ui(cancel, cancel + "\nWhen:\n- now\n"))

    def test_the_heading_of_an_event_is_a_segment_of_its_path(self):
        for bad in ("Cancel click", "!cancel-click", "[cancel-click]"):
            self.assertIn("the heading of an event is the last segment of its path",
                          self.ui("### cancel-click", f"### {bad}"))
        self.write("docs/ui.md", UI.replace("## Page Board", "### lost\n\nOn:\n- start\n\n## Page Board", 1))
        self.assertIn("an event is under its page, dialog or component", self.check("spec", code=1))

    def test_an_event_has_a_test(self):
        self.write("tests/test_ui.py", "# /ui/dialog-rename/cancel-click\n")
        out = self.check("tests", code=1)
        self.assertNotIn("/ui/dialog-rename/cancel-click", out)
        self.assertIn("/ui/dialog-rename/title-escape has no test", out)

    def test_a_trigger_by_operation(self):
        rename = "- /boards/operations/rename: "
        for good in ("renamed", "unknown, owner", "unauthenticated", "any answer or none"):
            self.ui("- arrival\n", f"- arrival\n{rename}{good}\n", code=0)
        self.assertIn("/ui/page-board/show: gone is no case of /boards/operations/rename",
                      self.ui("- arrival\n", f"- arrival\n{rename}renamed, gone\n"))
        self.assertIn('trigger "/boards/operations/rename" is not `<call or operation>: <case>, <case>`',
                      self.ui("- arrival\n", "- arrival\n- /boards/operations/rename\n"))
        self.assertIn('trigger "/ui/page-board: shown" is not `<call or operation>: <case>, <case>`',
                      self.ui("- arrival\n", "- arrival\n- /ui/page-board: shown\n"))
        self.assertIn("/boards/operations/gone does not resolve",
                      self.ui("- arrival\n", "- arrival\n- /boards/operations/gone: renamed\n"))

    def test_an_event_is_not_triggered_by_the_operation_it_runs(self):
        self.assertIn("/ui/page-board/show: /boards/operations/show-board triggers it, and it makes it",
                      self.ui("- arrival\n", "- arrival\n- /boards/operations/show-board: unknown\n"))

    def test_a_trigger_does_not_reach_its_operation(self):
        self.assertIn("/accounts/operations/clean-up is run by no",
                      self.api("## Clean up sessions" + API.split("## Clean up sessions")[1], "", code=0))
        self.write("docs/ui.md", UI.replace("- arrival\n", "- arrival\n- /accounts/operations/clean-up: cleaned\n"))
        self.assertIn("/accounts/operations/clean-up is run by no", self.check("spec"))

    def test_a_trigger_names_its_kind(self):
        self.ui("- arrival\n", "- start\n- every 60 seconds\n- /ui/dialog-rename/save-click/renamed\n", code=0)
        self.assertIn('/ui/page-board/show: trigger "close of dialog" is not `close of ./<dialog>`',
                      self.ui("- arrival\n", "- close of dialog\n"))
        self.assertIn("/ui/page-board/rename-click: ./edit is no element of /ui/page-board",
                      self.ui("click on a ./rename\n", "click on a ./edit\n"))
        self.assertIn("/ui/page-board/show: ./items is no dialog of /ui/page-board",
                      self.ui("close of ./dialog", "close of ./items"))

    def test_a_trigger_in_plain_words(self):
        self.ui("- arrival\n", "- Ctrl+S, wherever the focus is\n- the network comes back\n"
                "- 5 seconds after ./message was last shown\n", code=0)
        self.assertIn("/ui/page-board/show: ./gone is no element of /ui/page-board",
                      self.ui("- arrival\n", "- 5 seconds after ./gone was last shown\n"))

    def test_an_effect_in_plain_words(self):
        self.ui("Does:\n- closes\n", "Does:\n- saves the file `board.csv`, containing ./title\n- closes\n", code=0)

    def test_an_item_with_a_condition(self):
        self.ui("Does:\n- closes\n", "Does:\n- closes if ./title is empty\n- ./title empty otherwise\n", code=0)
        self.assertIn("./gone is no dialog of /ui/dialog-rename",
                      self.ui("Does:\n- closes\n", "Does:\n- closes ./gone if ./title is empty\n"))

    def test_the_clauses_of_a_section(self):
        self.assertIn("View: is no clause of an event of ui",
                      self.ui("View:\n1. [title] The board", "### x\n\nOn:\n- arrival\n\nDoes:\n- nothing\n\n"
                              "View:\n1. [title] The board"))
        self.assertIn("Events: is no clause of a section of ui",
                      self.ui("View:\n1. [title] The board", "Events:\n1. [title] The board"))
        self.assertIn("Parts: is no clause of a section of ui",
                      self.ui("View:\n1. [title] The board", "Parts:\n1. [title] The board"))
        self.assertIn("a list outside a clause",
                      self.ui("Default inputs:\n- `visitor`", "- `visitor`"))
        self.assertIn("a line outside a list is a clause word on its own line",
                      self.ui("View:\n1. [title] The board", "Text:\n- /ui\n\nThe view.\n\nView:\n1. [title] The board"))

    def test_an_invalid_outcome_is_tagged_with_an_input(self):
        self.assertIn("/ui/dialog-rename/save-click/name: an outcome of Invalid: is tagged with an input "
                      "of /boards/operations/rename",
                      self.ui("Invalid:\n- [title]", "Invalid:\n- [name]"))

    def test_an_invalid_outcome_may_have_a_condition(self):
        old = "  - ./message shows \"A title is not empty.\"\n"
        old = "- [title]\n" + old
        new = lambda head: f"1. {old[2:]}2. {head}\n  - ./message shows \"Too long.\"\n"
        self.ui(old, new("[long] When `title` is over\n  80 characters:"), code=0)
        self.write("tests/test_ui.py", "# /ui/dialog-rename/save-click/title\n")
        self.assertIn("/ui/dialog-rename/save-click/long has no test", self.check("tests", code=1))
        self.assertIn("/ui/dialog-rename/save-click/long: an outcome of Invalid: is tagged with an input "
                      "of /boards/operations/rename, or says When <condition>:",
                      self.ui(old, new("[long]")))
        self.assertIn("/ui/dialog-rename/save-click/id: the tag of an input stands for a value not of its type",
                      self.ui(old, new("[id] When `id` is 0:")))
        self.assertIn("tag [owner] already used in this section", self.ui(old, new("[owner] When `id` is 0:")))
        self.assertIn("/ui/dialog-rename/save-click: Invalid: several items are numbered",
                      self.ui(old, new("[long] When `title` is long:").replace("1. ", "- ").replace("2. ", "- ")))

    def test_the_outcomes_of_invalid_may_be_numbered(self):
        old = "- [title]\n  - ./message shows \"A title is not empty.\"\n"
        new = ("1. [title]\n   - ./message shows \"A title is not empty.\"\n"
               "2. [{}] When `title` is over\n   80 characters:\n   - ./message shows \"Too long.\"\n")
        self.ui(old, new.format("long"), code=0)
        self.assertIn("tag [owner] already used in this section", self.ui(old, new.format("owner")))

    def test_an_invalid_answer_of_a_call_has_a_condition(self):
        old = "Answers:\n- [unknown]"
        new = lambda item: f"Invalid:\n- {item}\n\n{old}"
        long = new("[long] When `title` is over 80 characters: 422, error `long`.")
        self.api(old, long, code=0)
        for item in ("[long] 422, error `long`.", "[long] When `title` is long.", "When `title` is long: 422."):
            self.assertIn("/api/rename: an item of Invalid: is tagged, and says When <condition>: <answer>",
                          self.api(old, new(item)))
        self.assertIn("tag [owner] already used in this section", self.api(old, new("[owner] When `id` is 0: 422.")))

    def test_a_failure_holds_one_outcome(self):
        self.assertIn("/ui/dialog-rename/save-click: Failure: holds one outcome",
                      self.ui("- [offline]\n  - ./message shows \"Not saved, try again.\"\n",
                              "- [offline]\n  - ./message shows \"Not saved, try again.\"\n"
                              "- [late]\n  - ./message shows \"Too slow.\"\n"))

    def test_the_outcome_clauses_in_order(self):
        self.assertIn("Outcomes: comes before Failure:",
                      self.ui("Outcomes:\n- [unknown]\n  - ./message shows \"This board no longer exists.\"\n"
                              "- [shown]\n  - ./title and ./items show its result\n\n"
                              "Failure:\n- [offline]\n  - ./message shows \"The board cannot be shown now.\"\n",
                              "Failure:\n- [offline]\n  - ./message shows \"The board cannot be shown now.\"\n\n"
                              "Outcomes:\n- [unknown]\n  - ./message shows \"This board no longer exists.\"\n"
                              "- [shown]\n  - ./title and ./items show its result\n"))

    def test_outcomes_follow_a_run(self):
        self.assertIn("/ui/dialog-rename/cancel-click: Outcomes: follows an event that calls or runs something",
                      self.ui("### cancel-click\n\nOn:\n- click on ./cancel\n\nDoes:\n- closes\n",
                              "### cancel-click\n\nOn:\n- click on ./cancel\n\nDoes:\n- closes\n\nOutcomes:\n"
                              "- [done]\n  - closes\n"))

    def test_brackets_only_define_a_tag(self):
        self.assertIn("[items]: brackets only define a tag; cite it by its path",
                      self.ui("./title and ./items show", "./title and [items] show"))

    def test_a_relative_path_is_under_its_section(self):
        self.write("docs/notes.md", "# Notes\n\n## Part\n\n- [a] A.\n- [b] Unlike ./a.\n- [c] Unlike ./d.\n")
        out = self.check("spec", code=1)
        self.assertNotIn("/notes/part/a does not resolve", out)
        self.assertIn("/notes/part/d does not resolve", out)

    def test_an_input_has_a_source(self):
        self.assertIn("/ui/dialog-rename/save-click: input id of /boards/operations/rename has no source",
                      self.ui(" with `id` from `item`", ""))
        self.assertIn("input visitor of /boards/operations/show-board has no source",
                      self.ui("Default inputs:\n- `visitor`: the visitor of this browser, from /outbound/rate.\n\n", ""))
        self.assertIn("input id of /boards/operations/show-board has no source",
                      self.ui("- `/boards/<id>`", "- `/boards`"))

    def test_the_sections_of_ui(self):
        self.assertIn('section "Rename" is Page <name>, Dialog <name> or Component <name>',
                      self.ui("## Dialog Rename", "## Rename"))
        self.assertIn("/ui/page-board: a page starts with Route:",
                      self.ui("Route:\n- `/boards/<id>`\n\n", ""))
        self.assertIn("a ## named General",
                      self.ui("Default inputs:\n- `visitor`", "## General\n\nDefault inputs:\n- `visitor`"))

    def test_a_ui_folder(self):
        (self.root / "docs/ui.md").unlink()
        self.map("_ui", "general", "page-board", "dialog-rename")
        self.write("docs/_ui/general.md", "# App: general\n\n" + UI_GENERAL)
        folder = lambda text: text.split("\n", 1)[1].replace("\n### ", "\n## ")
        self.write("docs/_ui/page-board.md", "# App: Page Board\n" + folder(UI_BOARD))
        self.write("docs/_ui/dialog-rename.md", "# App: Dialog Rename\n" + folder(UI_RENAME))
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("tests/test_ui.py", "# /ui/page-board/show/shown\n# /ui/general/unauthenticated\n# /ui/readme\n")
        out = self.check("tests", code=1)
        self.assertIn("/ui/readme does not resolve", out)
        self.assertNotIn("/ui/page-board/show/shown", out)
        self.assertNotIn("/ui/general/unauthenticated", out)
        self.write("docs/_ui/dialog-rename.md", "# App: Dialog Rename\n" +
                   folder(UI_RENAME).replace("- [renamed]\n  - closes\n", ""))
        self.assertIn("/ui/dialog-rename/save-click/renamed is missing", self.check("spec", code=1))
        self.write("docs/_ui/dialog-rename.md", "# App: Rename\n## Dialog Rename\n" + folder(UI_RENAME))
        out = self.check("spec", code=1)
        self.assertIn("the title is not `# <software>: dialog-rename`", out)
        self.assertIn("the heading of an event is the last segment of its path", out)

    def test_a_follow_up_is_an_outcome(self):
        follow = "- close of ./dialog\n- /ui/dialog-rename/save-click/renamed\n"
        self.ui("- close of ./dialog\n", follow, code=0)
        self.assertIn("/ui/dialog-rename/save-click/gone does not resolve",
                      self.ui("- close of ./dialog\n", follow.replace("renamed", "gone")))

    def test_an_outcome_runs_no_operation(self):
        self.assertIn("/ui/page-board/show: an outcome calls and runs nothing: a follow-up does",
                      self.ui("  - ./title and ./items show its result\n",
                              "  - ./title and ./items show its result\n"
                              "  - runs /boards/operations/show-board\n"))

    def test_a_component_raises_its_values(self):
        dialog = """## Dialog Rename

Given:
- `item: string`

View:
1. [form] Component Title form.
2. [message] Initially hidden.

### form-submit

On:
- submit from ./form

Does:
- runs /boards/operations/rename with `id` from `item`

Outcomes:
- [unknown]
  - ./message shows "This item was deleted."
- [owner]
  - ./message shows "This item is no longer yours."
- [renamed]
  - closes

Failure:
- [offline]
  - ./message shows "Not saved, try again."

## Component Title form

View:
1. [title] Text field.
2. [ok] Button "OK".

### ok-click

On:
- click on ./ok

Does:
- raises submit with ./title
"""
        self.write("docs/ui.md", "# App: ui\n\n" + UI_GENERAL + "\n" + UI_BOARD + "\n" + dialog)
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/ui.md", "# App: ui\n\n" + UI_GENERAL + "\n" + UI_BOARD + "\n"
                   + dialog.replace(" with ./title", ""))
        self.assertIn("input title of /boards/operations/rename has no source", self.check("spec", code=1))

    def test_cases_share_a_line(self):
        owner = ("- [unknown]\n  - ./message shows \"This item was deleted.\"\n  - ./save disabled\n"
                 "- [owner]\n  - ./message shows \"This item is no longer yours.\"\n  - ./save disabled\n")
        shared = "- [unknown], [owner]\n  - ./message shows \"Gone.\"\n  - ./save disabled\n"
        self.ui(owner, shared, code=0)
        self.write("tests/test_ui.py", "# /ui/dialog-rename/save-click/owner\n")
        out = self.check("tests", code=1)
        self.assertNotIn("/ui/dialog-rename/save-click/owner", out)
        self.assertIn("/ui/dialog-rename/save-click/unknown has no test", out)
        self.assertIn("/ui/dialog-rename/save-click/owner is missing",
                      self.ui(owner, shared.replace(", [owner]", "")))
        self.assertIn("/ui/dialog-rename/save-click/gone is no case",
                      self.ui(owner, shared.replace("[owner]", "[owner], [gone]")))
        self.write("docs/ui.md", UI)
        self.api("- [unknown] 404, error `unknown`.\n- [owner] 403, error `not-yours`.", "- [unknown], [owner] 404.", code=0)

    def test_tags_share_a_line_only_in_an_interface(self):
        self.write("docs/notes.md", "# Notes\n\n## Part\n\n- [a], [b] A and B.\n")
        self.assertIn("[b]: several tags share a line only in an interface", self.check("spec", code=1))

    def test_nothing_is_the_outcome_of_a_case_that_cannot_happen(self):
        owner = "- [owner]\n  - ./message shows \"This item is no longer yours.\"\n  - ./save disabled\n"
        self.ui(owner, "- [!owner]\n  - nothing: the dialog opens only on the user's items\n", code=0)
        self.assertIn("/ui/dialog-rename/save-click: nothing: is the one item of an outcome that cannot happen",
                      self.ui(owner, "- [owner]\n  - nothing: the dialog opens only on the user's items\n"))
        self.assertIn("nothing: is the one item",
                      self.ui(owner, "- [!owner]\n  - nothing: never\n  - ./save disabled\n"))

    def test_an_event_runs_at_most_one_operation(self):
        self.assertIn("/ui/page-board/show: an event makes at most one call or run",
                      self.ui("- runs /boards/operations/show-board\n",
                              "- runs /boards/operations/show-board\n- runs /boards/operations/show-board\n"))

    def test_closes_its_own_dialog_or_one_it_holds(self):
        self.ui("- opens ./dialog with its item\n", "- opens ./dialog with its item\n- closes ./dialog\n",
                code=0)
        self.assertIn("/ui/page-board/rename-click: closes alone is in a dialog",
                      self.ui("- opens ./dialog with its item\n", "- closes\n"))
        self.assertIn("/ui/page-board/show: ./items is no dialog of /ui/page-board",
                      self.ui("  - ./title and ./items show its result\n",
                              "  - ./title and ./items show its result\n  - closes ./items\n"))

    def test_a_dialog_raises_its_values(self):
        board = UI_BOARD.replace("- opens ./dialog with its item\n",
                                 "- opens ./dialog with its item\n\n"
                                 "### dialog-done\n\nOn:\n- done from ./dialog\n\nDoes:\n"
                                 "- runs /boards/operations/rename\n\n"
                                 "Outcomes:\n- [unknown]\n  - ./message shows \"Gone.\"\n"
                                 "- [owner]\n  - ./message shows \"Not yours.\"\n"
                                 "- [renamed]\n  - closes ./dialog\n\n"
                                 "Failure:\n- [late]\n  - ./message shows \"Not saved.\"\n").replace(
            "[title] The board's title", "[heading] The board's title").replace("./title and", "./heading and")
        rename = UI_RENAME.replace("### title-escape\n\nOn:\n- escape on ./title\n\nDoes:\n- ./title empty\n",
                                   "### title-escape\n\nOn:\n- escape on ./title\n\nDoes:\n"
                                   "- raises done with ./title\n")
        self.write("docs/ui.md", "# App: ui\n\n" + UI_GENERAL + "\n" + board + "\n" + rename)
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/ui.md", "# App: ui\n\n" + UI_GENERAL + "\n" + board + "\n"
                   + rename.replace(" with ./title", ""))
        self.assertIn("/ui/page-board/dialog-done: input title of /boards/operations/rename has no source",
                      self.check("spec", code=1))

    def test_a_shared_failure(self):
        general = UI_GENERAL + "\nDefault failure:\n- [offline]\n  - ./message shows \"Not available now.\"\n"
        own = "\nFailure:\n- [offline]\n  - ./message shows \"The board cannot be shown now.\"\n"
        board = UI_BOARD.replace(own, "")
        self.write("docs/ui.md", "# App: ui\n\n" + general + "\n" + board + "\n" + UI_RENAME)
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("tests/test_ui.py", "# /ui/page-board/show/offline\n# /ui/dialog-rename/save-click/offline\n")
        out = self.check("tests", code=1)
        self.assertNotIn("/ui/page-board/show/offline", out)
        self.assertIn("/ui/general/offline has no test", out)

    def common(self, name, text):
        self.write("docs/common/README.md", readme("common").replace("- [_ui/]", "- [ui-admin.md](ui-admin.md): shared.\n- [_ui/]"))
        self.write(f"docs/common/{name}.md", f"# Common: {name}\n\n{text}")


    def test_common_answers_for_the_ui_of_every_domain(self):
        offline = "\nFailure:\n- [offline]\n  - ./message shows \"The board cannot be shown now.\"\n"
        shared = "Default outcomes:\n- [unauthenticated] Goes to the page Sign in.\n"
        self.write("docs/ui.md", UI.replace("\n" + shared, "").replace(offline, ""))
        self.assertIn("/ui/page-board/show/unauthenticated is missing", self.check("spec", code=1))
        self.common("ui-admin", shared)
        self.assertIn("/ui/page-board/show/unauthenticated is missing", self.check("spec", code=1))
        self.common("ui", shared + "\nDefault failure:\n- [offline]\n  - ./message shows \"Not available now.\"\n")
        (self.root / "docs/common/ui-admin.md").unlink()
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("tests/test_ui.py", "# /ui/page-board/show/offline\n# /ui/page-board/show/unauthenticated\n")
        out = self.check("tests", code=1)
        self.assertNotIn("/ui/page-board/show/offline", out)
        self.assertIn("/common/ui/general/offline has no test", out)

    def test_common_does_not_give_its_inputs(self):
        inputs = "Default inputs:\n- `visitor`: the visitor of this browser, from /outbound/rate.\n"
        self.write("docs/ui.md", UI.replace(inputs, ""))
        self.common("ui", inputs)
        self.assertIn("input visitor of /boards/operations/show-board has no source", self.check("spec", code=1))

    def test_a_document_replaces_an_answer_of_common(self):
        self.common("ui", "Default outcomes:\n- [unauthenticated] Goes to the page Board.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_failure_of_common_is_for_the_calls_without_one(self):
        self.common("outbound", "Default failure:\n- [lost] Dropped.\n")
        failure = "\nFailure:\n- [failed] Any other answer, or none within 10 s: dropped.\n"
        self.assertIn(failure, OUTBOUND)
        self.write("docs/outbound.md", OUTBOUND.replace(failure, ""))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_every_domain_depends_on_common_which_depends_on_none(self):
        self.common("model", "## Common\n\nStores nothing.\n\n## Title\n\nSubset of:\n- `string`\n")
        ops = IF_BOARDS.replace("- `title: string`", "- `title: /common/model/title`")
        self.write("docs/boards/operations.md", ops)
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/boards/README.md", readme("boards", "accounts").replace("- [/common](../common/README.md): common.\n", ""))
        out = self.check("spec", code=1)
        self.assertIn("/boards does not declare /common, the root, which every domain depends on", out)
        self.assertIn("1 finding(s).", out)
        self.common("ui", "Rules:\n- [x] As /boards/operations/rename.\n")
        self.assertIn("/boards/operations/rename: /common is the root, and cites no other domain",
                      self.check("spec", code=1))
        self.common("ui", "Rules:\n- [x] Escape closes a dialog.\n")
        self.domain("common", "boards")
        out = self.check("spec", code=1)
        self.assertIn("dependency cycle: /accounts -> /common -> /boards -> /accounts", out)

    def test_goes_to_the_route_of_a_page(self):
        escape = "- ./title empty\n"
        self.ui(escape, "- goes to `/boards/<board>?new=1`, `<board>` the one of the item\n", code=0)
        self.assertIn("goes to `/bords/<id>`: no page has this route",
                      self.ui(escape, "- goes to `/bords/<id>`\n"))
        self.ui(escape, "- goes to /ui/page-board, of the item\n", code=0)

    def test_a_held_section_cites_no_element_of_its_holder(self):
        title = "1. [title] Text field for a title; initially the item's title.\n"
        self.ui(title, title + "2. [note] Note; follows /ui/page-board/show/shown.\n", code=0)
        self.assertIn("/ui/dialog-rename: /ui/page-board/title is an element of /ui/page-board, which holds it",
                      self.ui("1. [title] Text field for a title; initially the item's title.",
                              "1. [title] Text field for a title; initially /ui/page-board/title."))

    def test_a_rule_of_the_ui_is_tagged(self):
        view = "\n### save-click"
        self.ui(view, "\nRules:\n- [lang] In English.\n" + view, code=0)
        self.assertIn("/ui/dialog-rename: a rule of Rules: is tagged",
                      self.ui(view, "\nRules:\n- In English.\n" + view))

    def test_tests_cite_in_comments(self):
        self.write("tests/test_ui.js", 'route = "/ui/nowhere"\n'
                   'x = 1  # /ui/page-board/show/shown\n'
                   '# a route, "GET /ui/quoted"\n'
                   '/* /ui/gone\n   /ui/also-gone */ y = "/ui/code"\n'
                   'run(cmd --path /ui/flag)\n')
        out = self.check("tests", code=1)
        for quiet in ("/ui/nowhere", "/ui/quoted", "/ui/code", "/ui/flag", "/ui/page-board/show/shown "):
            self.assertNotIn(quiet, out)
        self.assertIn("/ui/gone does not resolve", out)
        self.assertIn("/ui/also-gone does not resolve", out)

    def test_each_case_of_a_call_has_its_line(self):
        self.assertIn("/api/rename/owner is missing: each case of /boards/operations/rename has its line",
                      self.api("- [owner] 403, error `not-yours`.\n", ""))
        self.assertIn("/api/clean-up-sessions/cleaned is missing",
                      self.api("Answers:\n- [cleaned] Exit code 0.\n", ""))

    def test_a_call_answers_only_cases(self):
        self.assertIn("/api/rename/gone is no case of /boards/operations/rename",
                      self.api("- [renamed] 200.", "- [renamed] 200.\n- [gone] 410."))

    def test_a_call_replaces_an_answer_of_the_anonymous_section(self):
        self.assertIn("All checks pass.",
                      self.api("- [renamed] 200.", "- [renamed] 200.\n- [unauthenticated] 200.", code=0))
        for same in ("- [unauthenticated] 401, error `signed-out`.", "- [unauthenticated] 401, error\n  `signed-out`."):
            self.assertIn("/api/rename/unauthenticated: the default already gives this answer",
                          self.api("- [renamed] 200.", "- [renamed] 200.\n" + same))

    def test_only_an_answer_of_the_anonymous_section_answers_a_case(self):
        self.write("docs/api.md", API.replace("- [owner] 403, error `not-yours`.\n", "").replace(
            "- [malformed]", "- [owner] The owner is by the session.\n- [malformed]"))
        self.assertIn("/api/rename/owner is missing", self.check("spec", code=1))
        self.write("docs/api.md", API.replace("- [owner] 403, error `not-yours`.\n", "").replace(
            "error `signed-out`.\n", "error `signed-out`.\n- [owner] 403, error `not-yours`.\n"))
        self.write("docs/outbound.md", OUTBOUND.replace("- [owner] Dropped.\n", ""))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_call_has_its_binding_and_its_run(self):
        self.assertIn("/api/rename: a call starts with Call:, or Trigger: for a call by the system",
                      self.api("Call:\n- `PATCH /api/items/<id>` with `{\"title\": \"Groceries\"}`\n\n", ""))
        self.assertIn("/api/rename: a call has Runs:, the operation it runs",
                      self.api("Runs:\n- /boards/operations/rename\n\n", ""))
        self.assertIn("/api/clean-up-sessions: the trigger of a call by the system is tagged",
                      self.api("- [nightly] Every day", "- Every day"))

    def test_a_static_file_has_no_run_and_one_answer(self):
        old = "## Clean up sessions\n"
        robots = "## Robots\n\nCall:\n- `GET /robots.txt`\n\nAnswers:\n- [robots] 200, plain text.\n"
        self.api(old, robots + "\n" + old, code=0)
        message = "/api/robots: a call has Runs:, the operation it runs, or is a static file"
        for bad in (robots + "- [gone] 410.\n",
                    robots.replace("Answers:", "Invalid:\n- [big] When it is big: 413.\n\nAnswers:")):
            self.assertIn(message, self.api(old, bad + "\n" + old))

    def test_the_anonymous_section_refuses_by_conditions(self):
        self.assertIn("/api/general: an item of Invalid: is tagged, and says When <condition>: <answer>",
                      self.api("[malformed] When an input", "[malformed] An input"))

    def test_a_call_that_fetches_has_its_failure(self):
        runs = "- /boards/operations/rename\n\nAnswers:"
        fetch = "- /boards/operations/rename\n\nWith:\n- `title`: from /outbound/rate with `id`\n\n"
        own = "Failure:\n- [unfetched] 503.\n\n"
        self.assertIn("/api/rename: a call that fetches has Failure:, its own or a default",
                      self.api(runs, fetch + "Answers:"))
        self.api(runs, fetch + own + "Answers:", code=0)
        general = API.replace("Default answers:", "Default failure:\n- [down] 503.\n\nDefault answers:")
        self.write("docs/api.md", general.replace(runs, fetch + "Answers:"))
        self.check("spec")
        self.write("docs/api.md", general.replace(runs, fetch + own.replace("503", "504") + "Answers:"))
        self.check("spec")
        self.write("docs/api.md", general.replace(runs, fetch + "Failure:\n- [down] 503.\n\nAnswers:"))
        self.assertIn("/api/rename: Failure: is the same as its default", self.check("spec", code=1))
        self.assertIn("/api/rename: Failure: holds one tagged item",
                      self.api(runs, fetch + own.replace("503.", "503.\n- [late] 504.") + "Answers:"))

    def test_an_api_folder(self):
        (self.root / "docs/api.md").unlink()
        general = API.split("\n", 2)[2].split("## Rename")[0]
        rename = API.split("## Rename\n", 1)[1].split("## Clean")[0]
        clean = API.split("## Clean up sessions\n", 1)[1]
        self.map("_api", "general", "rename", "clean-up-sessions")
        self.write("docs/_api/general.md", "# App: general\n\n" + general)
        self.write("docs/_api/rename.md", "# App: Rename\n" + rename)
        self.write("docs/_api/clean-up-sessions.md", "# App: Clean up sessions\n" + clean)
        self.assertIn("All checks pass.", self.check("spec"))
        self.map("_api", "general", "rename")
        self.assertIn("docs/_api/README.md:1: Sections: does not list clean-up-sessions.md", self.check("spec", code=1))
        (self.root / "docs/_api/README.md").unlink()
        self.assertIn("docs/_api:0: no README.md, whose Sections: lists clean-up-sessions.md, general.md, rename.md",
                      self.check("spec", code=1))
        self.map("_api", "general", "rename", "clean-up-sessions")
        self.write("docs/_api/rename.md", "# App: Rename\n" + rename.replace("- [owner] 403, error `not-yours`.\n", ""))
        self.assertIn("/api/rename/owner is missing", self.check("spec", code=1))

    def outbound(self, old, new, code=1):
        self.assertIn(old, OUTBOUND)
        self.write("docs/outbound.md", OUTBOUND.replace(old, new))
        return self.check("spec", code=code)

    def test_outbound_runs_no_operation(self):
        self.assertIn("/outbound/notice: outbound.md runs no operation",
                      self.outbound("- [sent] An answer 2xx.", "- [sent] An answer 2xx: runs\n  /accounts/operations/clean-up."))

    def test_a_send_follows_a_case(self):
        self.assertIn("/outbound/notice: After: cites /boards/operations/rename, no case of an operation",
                      self.outbound("After:\n- /boards/operations/rename/renamed\n\nRequest:\n- [message]",
                                    "After:\n- /boards/operations/rename\n\nRequest:\n- [message]"))
        self.assertIn("/outbound/mirror: After: cites /boards/operations/show-board/gone",
                      self.outbound("- /boards/operations/show-board/shown", "- /boards/operations/show-board/gone"))

    def test_a_call_has_its_request(self):
        self.assertIn("/outbound/notice: a call has Request:, its one tagged item",
                      self.outbound("Request:\n- [message] Email to the owner of the item.\n\n", ""))

    def test_a_call_has_its_failure(self):
        self.assertIn("/outbound/rate: a call has Failure:, its one tagged item",
                      self.outbound("\nFailure:\n- [failed] Any other answer, or none within 2 s: fails.\n", ""))

    def test_a_default_failure_is_for_the_sends_without_one(self):
        general = "Default failure:\n- [failed] Any other answer: dropped.\n\nDefault delivery:\n- [!stop]"
        shared = OUTBOUND.replace("Default delivery:\n- [!stop]", general)
        self.write("docs/outbound.md", shared)
        self.check("spec")
        own = "\nFailure:\n- [failed] Any other answer, or none within 10 s: dropped.\n"
        self.write("docs/outbound.md", shared.replace(own, ""))
        self.check("spec")
        self.write("docs/outbound.md", OUTBOUND.replace(own, ""))
        self.assertIn("/outbound/notice: a call has Failure:, its one tagged item", self.check("spec", code=1))
        self.write("docs/outbound.md", shared.replace(
            "\nFailure:\n- [failed] Any other answer, or none within 2 s: fails.\n", ""))
        self.assertIn("/outbound/rate: a call has Failure:, its one tagged item", self.check("spec", code=1))

    def test_a_send_replaces_a_default(self):
        sent = "- [failed] Any other answer, or none within 10 s: dropped.\n"
        own = sent + "\nDelivery:\n- [!lost] Lost at a stop.\n"
        self.outbound(sent, own, code=0)
        self.write("docs/outbound.md", OUTBOUND.replace(sent, own.replace("- [!lost] Lost at a stop.", "- Lost at a stop.")))
        self.assertIn("/outbound/notice: Delivery: holds one tagged item", self.check("spec", code=1))
        self.assertIn("/outbound/notice: Delivery: is the same as its default",
                      self.outbound(sent, own.replace("Lost at a stop.", "A send not finished when the software stops is lost.")))

    def test_for_each_is_in_a_send(self):
        each = "For each:\n- `person`: a string, among `people`.\n\nRequest:\n- "
        self.outbound("Request:\n- [message]", each + "[message]", code=0)
        self.assertIn("/outbound/rate: For each: is in a send, which has After:",
                      self.outbound("Request:\n- [query]", each + "[query]"))

    def test_an_outbound_answer_triggers_a_call_by_the_system(self):
        self.api("[nightly] Every day at 03:00.", "[nightly] On /outbound/notice/failed.", code=0)
        self.assertIn("/outbound/notice/gone does not resolve",
                      self.api("[nightly] Every day at 03:00.", "[nightly] On /outbound/notice/gone."))

    def test_an_outbound_folder(self):
        (self.root / "docs/outbound.md").unlink()
        self.write("docs/_outbound/README.md", "# App: outbound index\n\nSections:\n- [Notice](notice.md)\n")
        self.write("docs/_outbound/notice.md", "# App: Notice\n\nAfter:\n- /boards/operations/rename/gone\n\n"
                   "Request:\n- [message] Email.\n\nFailure:\n- [failed] Dropped.\n")
        self.assertIn("/outbound/notice: After: cites /boards/operations/rename/gone", self.check("spec", code=1))

    def test_an_operation_cites_no_interface(self):
        self.write("docs/boards/operations.md", IF_BOARDS.replace(
            "When no item has `id`.", "When no item has `id`, as /api/rename/unknown says."))
        self.assertIn("/api/rename/unknown: an operation never cites an interface",
                      self.check("spec", code=1))


class Technical(Project):

    def test_the_items_of_checks(self):
        def checks(text):
            self.write("docs/common/technical.md", TECHNICAL.replace("- Full: `pytest`.\n", text))
            return self.check("spec", code=None)
        self.assertIn("All checks pass.", checks("- Full: `pytest`.\n- Impacted: `pytest`.\n- Release: `all`.\n"))
        self.assertIn("/common/technical: Checks: has Full: twice", checks("- Full: `pytest`.\n- Full: `lint`.\n"))
        self.assertIn("/common/technical: an item of Checks: is Full:, Impacted:, Release:",
                      checks("- Full: `pytest`.\n- Lint: `ruff`.\n"))
        self.assertIn("/common/technical: Checks: has no Full: item", checks("- Impacted: `pytest`.\n"))

    def test_the_top_level_has_technical_and_security(self):
        (self.root / "docs/common/technical.md").unlink()
        (self.root / "docs/security.md").unlink()
        out = self.check("spec", code=1)
        self.assertIn("no technical.md in common/", out)
        self.assertIn("no security.md at the top level", out)
        self.domain("tasks")
        self.write("docs/tasks/technical.md", TECHNICAL.replace("# Common:", "# Tasks:"))
        self.assertIn("no technical.md in common/", self.check("spec", code=1))

    def test_the_required_clauses(self):
        self.write("docs/common/technical.md", "# Common: technical\n\nStack:\n- Python.\n")
        out = self.check("spec", code=1)
        self.assertIn("/common/technical has no Test levels:", out)
        self.assertIn("/common/technical has no Checks:", out)
        self.write("docs/common/technical.md", TECHNICAL.replace("Test budget:\n- Unit: at most 1 min.\n\n", ""))
        self.assertIn("/common/technical has no Test budget:", self.check("spec", code=1))
        self.write("docs/common/technical.md", TECHNICAL.replace("- Full: `pytest`.", "- Impacted: `pytest`."))
        self.assertIn("Checks: has no Full: item", self.check("spec", code=1))

    def test_clauses_in_their_order(self):
        self.write("docs/common/technical.md", TECHNICAL.replace("Stack:", "Conventions:\n- Short.\n\nStack:"
                                                          ).replace("Checks:", "Deployment:\n- A.\n\nChecks:"))
        out = self.check("spec", code=1)
        self.assertIn("Deployment: is no clause of the anonymous section of technical", out)
        self.assertIn("Stack: comes before Conventions:", out)

    def test_a_tag_starts_with_bang(self):
        self.write("docs/common/technical.md", TECHNICAL.replace("- Python 3.13.", "- [hashed] Argon2.\n- [!token] 128 bits."))
        out = self.check("spec", code=1)
        self.assertIn("[hashed]: a tag of technical.md starts with !", out)
        self.assertNotIn("[!token]", out)
        self.write("docs/common/technical.md", TECHNICAL.replace("- Python 3.13.", "- [!token] 128 bits."))
        self.write("docs/notes.md", "# Notes\n\nSee /common/technical/general/token.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_tag_is_on_a_rule_or_a_fact(self):
        self.write("docs/common/technical.md", TECHNICAL.replace("Test levels:\n- ", "Test levels:\n- [!fast] ", 1))
        self.assertIn("[!fast]: a tag is under Conventions:, a rule of the code, Stack: or Channels:, a fact of the environment",
                      self.check("spec", code=1))

    def test_a_domain_has_only_its_conventions(self):
        self.domain("tasks")
        self.write("docs/tasks/technical.md", "# Tasks: technical\n\nConventions:\n- Short names.\n")
        self.check("spec")
        self.write("docs/tasks/technical.md", "# Tasks: technical\n\nStack:\n- Rust.\n\n## Worker\n\nWorks.\n")
        out = self.check("spec", code=1)
        self.assertIn("/tasks/technical: Stack: is in the technical.md of common", out)
        self.assertIn("/tasks/technical/worker: a part is in the technical.md of common", out)


class Root(Project):
    """The root: the top level without a domain, else the one domain that
    depends on no other, whatever its name."""

    def flat(self):
        """Moves technical.md to the top level, and removes common."""
        (self.root / "docs/common/README.md").unlink()
        (self.root / "docs/common/technical.md").rename(self.root / "docs/technical.md")
        self.write("docs/technical.md", TECHNICAL.replace("# Common:", "# App:"))
        self.write("docs/README.md", README.replace("Depends on:\n- [/common](common/README.md): how it is built.\n", ""))

    def rename(self, name):
        """The root, common until then, takes another name."""
        for file in ("README", "technical"):
            text = self.read(f"docs/common/{file}.md").replace("# Common:", f"# {name.capitalize()}:")
            (self.root / f"docs/common/{file}.md").unlink()
            self.write(f"docs/{name}/{file}.md", text)
        self.write("docs/README.md", self.read("docs/README.md").replace("common", name))

    def passes(self):
        self.assertIn("All checks pass.", self.check("spec"))

    def test_without_a_domain_the_top_level_is_the_root(self):
        self.flat()
        self.passes()
        (self.root / "docs/technical.md").unlink()
        self.assertIn("no technical.md at the top level", self.check("spec", code=1))

    def test_without_a_domain_the_parts_are_at_the_top_level(self):
        self.flat()
        self.write("docs/technical.md", PARTS.replace("# Common:", "# App:"))
        self.write("docs/operations.md", OPERATIONS.replace("## Add", "Part:\n- /technical/server\n\n## Add"))
        self.write("docs/api.md", "# App: api\n\nFormat:\n- JSON.\n")
        self.passes()
        self.write("docs/operations.md", OPERATIONS.replace("## Add", "Part:\n- /technical/general\n\n## Add"))
        self.assertIn("/technical/general is no part of technical.md", self.check("spec", code=1))

    def test_the_root_has_any_name(self):
        self.rename("base")
        self.domain("tasks")
        self.write("docs/tasks/README.md", readme("tasks").replace("common", "base"))
        self.passes()
        self.write("docs/tasks/technical.md", "# Tasks: technical\n\nStack:\n- Rust.\n")
        self.assertIn("/tasks/technical: Stack: is in the technical.md of base", self.check("spec", code=1))
        (self.root / "docs/tasks/technical.md").unlink()
        (self.root / "docs/base/technical.md").unlink()
        self.assertIn("no technical.md in base/", self.check("spec", code=1))

    def test_the_root_may_be_the_only_domain(self):
        self.rename("tasks")
        self.write("docs/tasks/operations.md", OPERATIONS.replace("# App:", "# Tasks:"))
        self.passes()

    def test_the_root_gives_its_defaults_whatever_its_name(self):
        shared = "Default outcomes:\n- [unauthenticated] Goes to the page Sign in.\n"
        (self.root / "docs/operations.md").unlink()
        self.rename("base")
        for name, text, deps in (("accounts", IF_ACCOUNTS, ()), ("boards", IF_BOARDS, ("accounts",))):
            self.domain(name, *deps)
            self.write(f"docs/{name}/README.md", readme(name, *deps).replace("common", "base"))
            self.write(f"docs/{name}/operations.md", text)
        self.write("docs/api.md", API)
        self.write("docs/outbound.md", OUTBOUND)
        self.write("docs/ui.md", UI.replace("\n" + shared, ""))
        self.assertIn("/ui/page-board/show/unauthenticated is missing", self.check("spec", code=1))
        self.write("docs/base/ui.md", "# Base: ui\n\n" + shared)
        self.passes()

    def test_only_one_domain_declares_none(self):
        self.domain("boards")
        self.domain("tasks")
        for name in ("boards", "tasks"):
            self.write(f"docs/{name}/README.md", f"# {name.capitalize()}: index\n{DOCUMENTS}")
        out = self.check("spec", code=1)
        message = "no root: /boards, /common, /tasks declare no domain, and only one may"
        self.assertIn(message, out)
        self.assertIn(message, self.check("tests", code=1))
        self.write("docs/tasks/README.md", readme("tasks"))
        (self.root / "docs/boards/README.md").unlink()
        self.write("docs/boards/model.md", "# Boards: model\n")
        self.assertIn("no root: /boards (no README.md), /common declare no domain", self.check("spec", code=1))

    def test_without_a_root_nothing_else_is_checked(self):
        self.domain("tasks")
        self.write("docs/tasks/README.md", f"# Tasks: index\n{DOCUMENTS}")
        (self.root / "docs/security.md").unlink()
        self.assertIn("1 finding(s).", self.check("spec", code=1))
        self.domain("common", "tasks")
        self.write("docs/tasks/README.md", readme("tasks"))
        out = self.check("spec", code=1)
        self.assertIn("dependency cycle: /common -> /tasks -> /common", out)
        self.assertIn("no root: every domain declares another, and one must declare none", out)
        self.assertIn("2 finding(s).", out)

    def test_a_patch_that_removes_the_root_stops_its_feature(self):
        self.write("docs_future/x/BACKLOG.md", BACKLOG)
        self.commit()
        self.check("open", "x", "1")
        self.domain("tasks")
        self.write("docs/tasks/README.md", f"# Tasks: index\n{DOCUMENTS}")
        self.check("save", code=None)
        out = self.check("spec", code=1)
        self.assertIn("docs_future/x/1.patch: docs/README.md:1: no root: /common, /tasks declare no domain", out)
        self.assertIn("1 finding(s).", out)

    def test_the_top_level_declares_the_root(self):
        self.write("docs/README.md", README.replace("Depends on:\n- [/common](common/README.md): how it is built.\n", ""))
        out = self.check("spec", code=1)
        self.assertIn("the top level does not declare /common: it declares every domain", out)
        self.assertIn("1 finding(s).", out)

    def test_a_folder_of_domains_is_no_root(self):
        self.domain("shop/tasks")
        self.write("docs/shop/tasks/README.md", readme("tasks").replace("../common", "../../common"))
        self.passes()


# The page calls the api.md of the server; Show board is a call only the parts make.
PART_API = API.replace("## Clean up sessions", """## Show board

Runs:
- /boards/operations/show-board

## Clean up sessions""")
PART_UI = UI.replace("runs /boards/operations/", "calls /api/").replace("""Default inputs:
- `visitor`: the visitor of this browser, from /outbound/rate.

""", "")
PARTS = TECHNICAL.replace("Test levels:", """Architecture:
- The server also serves the pages.

Channels:
- [!page-server] Page to Server, over HTTP: a request or its answer may be lost.

Test levels:""") + """
## Server

Carries the accounts and the boards.

Instances:
- one

## Page

Carries what is shown.

Instances:
- one per page open
"""
SERVER, PAGE = "/common/technical/server", "/common/technical/page"


class Parts(Project):
    """The parts of technical.md, what is on each, and what passes
    between them."""

    def setUp(self):
        super().setUp()
        (self.root / "docs/operations.md").unlink()
        self.domain("accounts")
        self.domain("boards", "accounts")
        self.write("docs/common/technical.md", PARTS)
        self.part("accounts/operations", IF_ACCOUNTS)
        self.part("boards/operations", IF_BOARDS)
        self.part("ui", PART_UI, PAGE)
        self.part("api", PART_API)
        self.part("outbound", OUTBOUND)

    def part(self, name, text, part=SERVER, word="Part"):
        """Writes docs/<name>.md, its anonymous section starting with its part."""
        title, rest = text.split("\n\n", 1)
        self.write(f"docs/{name}.md", f"{title}\n\n{word}:\n- {part}\n\n{rest}")

    def technical(self, old, new, code=1):
        self.assertIn(old, PARTS)
        self.write("docs/common/technical.md", PARTS.replace(old, new))
        return self.check("spec", code=code)

    def finds(self, message):
        self.assertIn(message, self.check("spec", code=1))

    def passes(self):
        self.assertIn("All checks pass.", self.check("spec"))

    def test_parts_in_their_form_pass(self):
        out = self.check("spec")
        self.assertIn("All checks pass.", out)
        self.assertNotIn("Notice", out)

    def test_a_folder_of_parts(self):
        general, server, page = PARTS.split("\n## ")
        (self.root / "docs/common/technical.md").unlink()
        self.map("common/_technical", "general", "server", "page")
        self.write("docs/common/_technical/general.md", general.replace("Common: technical", "Common: general"))
        for text in (server, page):
            name, rest = text.split("\n", 1)
            self.write(f"docs/common/_technical/{name.lower()}.md", f"# Common: {name}\n{rest}")
        self.passes()

    def test_a_part_has_its_data_its_instances_and_a_stack(self):
        self.assertIn(f"{PAGE}: a part has a description", self.technical("Carries what is shown.\n\n", ""))
        self.assertIn(f"{PAGE}: a part has Instances:, one item",
                      self.technical("Instances:\n- one per page open\n", "Stack:\n- React.\n"))
        self.assertIn(f"{PAGE}: a part has Instances:, one item",
                      self.technical("- one per page open\n", "- one per page open\n- one\n"))
        self.assertIn("/common/technical has no Stack:, in the anonymous section or in every part",
                      self.technical("Stack:\n- Python 3.13.\n\n", ""))
        self.write("docs/common/technical.md", PARTS.replace("Stack:\n- Python 3.13.\n\n", "").replace(
            "- one\n", "- one\n\nStack:\n- Python.\n").replace("page open\n", "page open\n\nStack:\n- React.\n"))
        self.passes()

    def test_several_parts_have_their_architecture_and_channels(self):
        self.assertIn("/common/technical has no Architecture:, with several parts",
                      self.technical("Architecture:\n- The server also serves the pages.\n\n", ""))
        channels = PARTS[PARTS.index("Channels:"):PARTS.index("Test levels:")]
        self.assertIn("/common/technical has no Channels:, with several parts", self.technical(channels, ""))

    def test_a_channel_has_a_tag(self):
        channel = PARTS.split("Channels:\n- ")[1].split("] ")[0] + "] "
        self.assertIn("/common/technical: an item of Channels: has a tag", self.technical("- " + channel, "- "))

    def test_one_part_has_a_section_only_when_its_instances_talk(self):
        for name in ("ui", "outbound", "api"):
            (self.root / f"docs/{name}.md").unlink()
        page = PARTS[PARTS.index("\n## Page"):]
        self.write("docs/common/technical.md", PARTS.replace(page, "").replace("- one\n", "- one per phone\n"))
        self.passes()
        channels = PARTS[PARTS.index("Channels:"):PARTS.index("Test levels:")]
        self.write("docs/common/technical.md", PARTS.replace(page, "").replace(channels, ""))
        self.finds("/common/technical: software in one part has no section for it")

    def test_without_parts_nothing_names_one(self):
        self.write("docs/common/technical.md", TECHNICAL)
        self.finds("/api: Part: is for software in several parts")
        self.finds("docs/boards/operations.md:4: /boards/operations: Part: is for software in several parts")

    def test_a_part_is_a_section_of_technical(self):
        for name, text in (("boards/operations", IF_BOARDS), ("api", PART_API)):
            self.part(name, text, "/common/technical/general")
            self.finds("/common/technical/general is no part of technical.md")
            self.part(name, text, "/common/technical/gone")
            self.finds("/common/technical/gone does not resolve")
            self.part(name, text)

    def test_an_interface_has_its_part(self):
        self.write("docs/api.md", PART_API)
        self.finds("/api: an interface has Part:, its one part")

    def test_an_interface_of_common_with_only_defaults_has_no_part(self):
        self.write("docs/common/api.md", "# Common: api\n\nFormat:\n- JSON.\n")
        self.passes()
        self.write("docs/common/api.md", "# Common: api\n\n## Robots\n\nCall:\n- `GET /robots.txt`\n\n"
                   "Answers:\n- [robots] 200.\n")
        self.finds("/common/api: an interface has Part:, its one part")

    def test_the_interface_of_a_domain_names_a_part(self):
        (self.root / "docs/outbound.md").unlink()
        send = "# Boards: outbound\n\n## Notice" + OUTBOUND.split("## Notice")[1].split("\n## Mirror")[0]
        self.part("boards/outbound", send)
        self.passes()

    # the state and the operations

    def model(self, *states):
        """The model of boards, a state per (name, part, field)."""
        self.part("boards/operations", INITIAL_BOARDS)
        self.write("docs/boards/model.md", "# Boards: model\n" + "".join(
            f"\n## {name}\n\nPart:\n- {part}\n\nState:\n- `{field}: string`\n" for name, part, field in states))

    def test_a_state_per_part(self):
        self.model(("Boards", SERVER, "title"), ("Draft", PAGE, "text"))
        self.passes()
        self.model(("Boards", SERVER, "title"), ("Draft", SERVER, "text"))
        self.finds("/boards/model/draft and /boards/model/boards: one state per part in a domain")
        self.write("docs/boards/model.md", "# Boards: model\n\n## Boards\n\nState:\n- `title: string`\n")
        self.finds("/boards/model/boards: with several parts, a state has Part:, its one part")

    def test_only_a_state_has_a_part(self):
        self.model(("Boards", SERVER, "title"))
        self.write("docs/boards/model.md", self.read("docs/boards/model.md")
                   + f"\n## Size\n\nPart:\n- {SERVER}\n\nFields:\n- `x: integer`\n")
        self.finds("/boards/model/size: only a state has Part:")

    def test_the_operations_of_a_domain_have_their_part(self):
        self.write("docs/boards/operations.md", IF_BOARDS)
        self.finds("/boards/operations: with several parts, it has Part:, or Default part:")

    def test_an_operation_has_its_own_part_only_beside_a_default(self):
        note = IF_BOARDS + f"\n## Note\n\nPart:\n- {PAGE}\n\nCases:\n- [noted] Effect: a note.\n"
        self.part("boards/operations", note, word="Default part")
        self.assertIn("All checks pass.", self.check("spec"))
        self.part("boards/operations", note)
        self.finds("/boards/operations/note: an operation has its Part: only when the document has Default part:")
        self.part("boards/operations", note.replace(PAGE, SERVER), word="Default part")
        self.finds("/boards/operations/note: its Part: is the default one")
        self.part("boards/operations", note, f"{SERVER}\n- {PAGE}", word="Default part")
        self.finds("/boards/operations: Default part: names one part")

    def test_an_operation_uses_the_state_of_its_part(self):
        self.model(("Boards", SERVER, "title"), ("Kept draft", PAGE, "text"))

        def note(guard, *parts, inputs="text: string"):
            own = "Part:\n" + "".join(f"- {p}\n" for p in parts) + "\n" if parts else ""
            self.part("boards/operations", INITIAL_BOARDS + f"\n## Note\n\n{own}Inputs:\n- `{inputs}`\n\nCases:\n"
                      f"- [noted] When `{guard}` is empty.\n", word="Default part")
        for guard, parts in (("boards.title", ()), ("kept-draft.text", (PAGE,)), ("text", (PAGE, SERVER)),
                             ("<kept-draft>.text", ()), ("item.kept-draft.text", ())):
            note(guard, *parts)
            self.passes()
        note("kept-draft.text")
        self.finds(f"/boards/operations/note is on {SERVER}, and the state /boards/model/kept-draft on {PAGE}")
        note("boards.title", PAGE, SERVER)
        self.finds("/boards/operations/note names the state /boards/model/boards: an operation on several parts")
        note("kept-draft.text", inputs="kept-draft: string")   # an input hides the state
        self.passes()

    def test_operations_of_one_transition_are_on_the_same_part(self):
        self.domain("base")
        self.part("base/operations", "# Base: operations\n\n## Grow\n\nCases:\n- [grown] Effect: it grows.\n")
        self.domain("more", "base")
        for more in ("## Grow\n\nRefines:\n- /base/operations/grow\n\nCases:\n- [grown] /base/operations/grow/grown applies.\n",
                     "## Double\n\nCases:\n- [doubled] Effect: runs /base/operations/grow.\n"):
            self.part("more/operations", "# More: operations\n\n" + more)
            self.passes()
            self.part("more/operations", "# More: operations\n\n" + more, PAGE)
            self.finds("operations of the same transition are on the same part")

    def test_a_migration_says_its_part(self):
        self.model(("Boards", SERVER, "title"), ("Draft", PAGE, "text"))
        migration = "# Boards: migrations\n\n## Trim\n\nEarlier:\n- `title` untrimmed.\n\nCases:\n- [!t] Effect: trimmed.\n"
        self.write("docs/boards/migrations.md", migration)
        self.finds("/boards/migrations/trim: /boards has states on several parts: a migration has Part:")
        self.write("docs/boards/migrations.md", migration.replace("Earlier:", f"Part:\n- {SERVER}\n\nEarlier:"))
        self.passes()

    # between the parts

    def ui(self, old, new):
        self.assertIn(old, PART_UI)
        self.part("ui", PART_UI.replace(old, new), PAGE)

    def test_an_interface_runs_the_operations_of_its_part(self):
        self.ui("calls /api/rename", "runs /boards/operations/rename")
        self.finds(f"/ui/dialog-rename/save-click: /boards/operations/rename is on {SERVER}: an interface runs")
        self.part("api", PART_API, PAGE)
        self.finds(f"/api/rename: /boards/operations/rename is on {SERVER}: an interface runs")

    def test_a_ui_calls_an_api_of_another_part(self):
        self.ui("calls /api/rename", "calls /boards/operations/rename")
        self.finds("/ui/dialog-rename/save-click: /boards/operations/rename is no call of an api.md")
        self.ui("calls /api/rename", "calls /api/gone")
        self.finds("/api/gone does not resolve")
        self.part("ui", PART_UI, SERVER)
        self.finds("/ui/dialog-rename/save-click: /api/rename is a call of its own part: it runs "
                   "/boards/operations/rename")

    def test_a_call_answers_each_case_of_its_operation(self):
        self.ui("- [renamed]\n  - closes\n", "")
        self.finds("/ui/dialog-rename/save-click/renamed is missing: each case of /boards/operations/rename")

    def test_a_call_gives_the_inputs_the_api_does_not(self):
        self.ui(" with `id` from `item`", "")
        self.finds("/ui/dialog-rename/save-click: input id of /api/rename has no source")
        self.part("api", PART_API.replace("## Rename\n\nCall:\n- `PATCH /api/items/<id>` with `{\"title\": \"Groceries\"}`\n\n"
                                          "Runs:\n- /boards/operations/rename\n",
                                          "## Rename\n\nRuns:\n- /boards/operations/rename\n\nWith:\n- `id`: the last item.\n"
                                          ).replace("Answers:\n- [unknown] 404, error `unknown`.\n"
                                                    "- [owner] 403, error `not-yours`.\n- [renamed] 200.\n\n", ""))
        self.passes()

    def test_a_call_has_a_failure(self):
        lost = "\nFailure:\n- [offline]\n  - ./message shows \"Not saved, try again.\"\n"
        self.ui(lost, "")
        self.finds("/ui/dialog-rename/save-click: a call has Failure:, its own or a default")
        self.part("ui", PART_UI.replace(lost, "").replace(
            "## Page Board", "Default failure:\n- [offline]\n  - ./message shows \"Try again.\"\n\n## Page Board", 1), PAGE)
        self.passes()

    def fetching(self, failure="Failure:\n- [unfetched] 503.\n\n", general=""):
        """The call Rename of api.md fetches its title."""
        runs = "Runs:\n- /boards/operations/rename\n\n"
        self.assertIn(runs, PART_API)
        text = PART_API.replace(runs, runs + "With:\n- `title`: from /outbound/rate with `id`\n\n" + failure)
        self.part("api", text.replace("Default answers:", general + "Default answers:", 1))

    def test_a_failure_tells_apart_a_failed_fetch(self):
        lost = "- [offline]\n  - ./message shows \"Not saved, try again.\"\n"
        failed = "- [unfetched]\n  - ./message shows \"No rate: nothing was changed.\"\n"
        wrong = "/ui/dialog-rename/save-click: Failure: holds one outcome, and may hold others"
        self.ui(lost, lost + failed)
        self.finds(wrong)
        self.fetching()
        self.passes()
        self.fetching("", "Default failure:\n- [unfetched] 503.\n\n")
        self.passes()
        self.fetching("Failure:\n- [down] 503.\n\n")
        self.finds(wrong)
        self.fetching()
        self.ui(lost, lost + failed + failed.replace("unfetched", "late"))
        self.finds(wrong)
        self.ui(lost, failed)
        self.passes()

    def test_a_failure_tells_apart_a_refusal(self):
        lost = "- [offline]\n  - ./message shows \"Not saved, try again.\"\n"
        refused = "- [unreadable]\n  - ./message shows \"Unreadable: nothing was changed.\"\n"
        wrong = "/ui/dialog-rename/save-click: Failure: holds one outcome, and may hold others"
        runs = "Runs:\n- /boards/operations/rename\n\n"
        invalid = "Invalid:\n- [unreadable] When `title` cannot be read: 422.\n\n"
        self.ui(lost, lost + refused)
        self.finds(wrong)
        self.part("api", PART_API.replace(runs, runs + invalid))
        self.passes()
        shared = "- [malformed] When an input is missing or not of its type: 422.\n"
        self.assertIn(shared, PART_API)
        self.part("api", PART_API.replace(shared, "1. " + shared[2:] + "2. " + invalid.split("- ")[1].strip() + "\n"))
        self.passes()
        # the default holds it too, for the calls that have it
        default = "Default failure:\n" + lost + refused + "\n## Page Board"
        self.part("ui", PART_UI.replace("\nFailure:\n" + lost, "").replace("## Page Board", default, 1), PAGE)
        self.passes()
        self.part("api", PART_API)
        self.finds("/ui/general: Default failure: holds one outcome, and may hold others")

    def test_a_default_failure_tells_apart_the_failures_of_its_calls(self):
        lost = "\nFailure:\n- [offline]\n  - ./message shows \"Not saved, try again.\"\n"
        failed = "- [unfetched]\n  - ./message shows \"No rate.\"\n"
        default = "Default failure:\n- [offline]\n  - ./message shows \"Try again.\"\n" + failed + "\n## Page Board"
        wrong = "/ui/general: Default failure: holds one outcome, and may hold others"
        self.part("ui", PART_UI.replace(lost, "").replace("## Page Board", default, 1), PAGE)
        self.finds(wrong)
        self.fetching()
        self.passes()

    def test_a_failed_fetch_has_its_outcome_when_the_answer_always_comes(self):
        lost = "- [offline]\n  - ./message shows \"Not saved, try again.\"\n"
        never = "- [!offline]\n  - nothing: the answer comes with the page\n"
        failed = "- [unfetched]\n  - ./message shows \"No rate.\"\n"
        wrong = "/ui/dialog-rename/save-click: Failure: cannot happen, but the fetch of /api/rename may fail"
        self.ui(lost, never)
        self.passes()
        self.fetching()
        self.finds(wrong)
        self.ui(lost, never.replace("offline", "unfetched"))
        self.finds(wrong)
        self.ui(lost, never + failed)
        self.passes()
        default = "Default failure:\n- [late]\n  - ./message shows \"Try again.\"\n"
        text = PART_UI.replace(lost, never)
        self.part("ui", text.replace("## Page Board", default + "\n## Page Board", 1), PAGE)
        self.finds(wrong)
        self.part("ui", text.replace("## Page Board", default + failed + "\n## Page Board", 1), PAGE)
        self.passes()

    def test_an_event_replaces_one_outcome_of_the_default(self):
        lost = "- [offline]\n  - ./message shows \"Not saved, try again.\"\n"
        failed = "- [unfetched]\n  - ./message shows \"No rate.\"\n"
        default = "Default failure:\n- [late]\n  - ./message shows \"Try again.\"\n" + failed + "\n## Page Board"
        text = PART_UI.replace("## Page Board", default, 1)
        self.assertIn(lost, text)
        self.fetching()
        self.part("ui", text, PAGE)
        self.passes()
        self.part("ui", text.replace(lost, failed.replace("No rate.", "No title.")), PAGE)
        self.passes()
        for same in (lost + failed, failed, lost.replace("Not saved, try", "Try")):
            self.part("ui", text.replace(lost, same), PAGE)
            self.finds("/ui/dialog-rename/save-click: Failure: is the same as its default")

    def test_a_default_outcome_is_cited_per_call(self):
        self.write("tests/test_ui.py", "# /ui/page-board/show/unauthenticated\n")
        self.assertNotIn("does not resolve", self.check("tests", code=1))

    def test_a_trigger_by_call(self):
        for good in ("renamed", "unknown, owner", "any answer or none"):
            self.ui("- close of ./dialog\n", f"- /api/rename: {good}\n")
            self.passes()
        self.ui("- close of ./dialog\n", "- /api/rename: gone\n")
        self.finds("/ui/page-board/show: gone is no case of /boards/operations/rename")
        self.ui("- close of ./dialog\n", "- /api/rename\n")
        self.finds('trigger "/api/rename" is not `<call or operation>: <case>, <case>`')
        self.ui("- close of ./dialog\n", "- /api/show-board: shown\n")
        self.finds("/ui/page-board/show: /api/show-board triggers it, and it makes it")
        self.ui("- close of ./dialog\n", "- /boards/operations/rename: renamed\n")
        self.finds("/ui/page-board/show: /boards/operations/rename is on another part: a trigger gives the call")

    def test_a_trigger_by_message(self):
        self.ui("- close of ./dialog\n", "- message /outbound/notice\n")
        self.passes()
        for bad in ("/outbound/rate", "/api/rename"):
            self.ui("- close of ./dialog\n", f"- message {bad}\n")
            self.finds(f"/ui/page-board/show: {bad} is no send of an outbound.md")

    def test_a_call_only_the_parts_make(self):
        answers = "Runs:\n- /boards/operations/show-board\n"
        self.part("api", PART_API.replace(answers, answers + "\nAnswers:\n- [unknown] 404.\n- [shown] 200.\n"))
        self.finds("/api/show-board: a call without Call: nor Trigger:, which only the parts make, has no Answers:")
        self.part("api", PART_API)
        self.ui("calls /api/show-board", "./title empty")
        self.assertIn("/api/show-board has no Call: nor Trigger:, and no part makes it", self.check("spec", code=None))

    def test_a_send_to_another_part(self):
        self.domain("mail")
        self.write("docs/mail/operations.md", f"# Mail: operations\n\nPart:\n- {PAGE}\n\n## Post\n\nInputs:\n- `to: string`\n"
                   "- `text: string`\n- `now: time`\n\nCases:\n1. [held] When it is there.\n2. [posted] Otherwise:\n"
                   "   - Effect: it is there.\n")
        api = (f"# Mail: api\n\nPart:\n- {PAGE}\n\nDefault inputs:\n- `now`: the clock.\n\n"
               "## Post\n\nRuns:\n- /mail/operations/post\n")
        self.write("docs/mail/api.md", api)
        send = ("\n## Post\n\nAfter:\n- /boards/operations/rename/renamed\n\nRequest:\n- [call] Calls /mail/api/post with "
                "`to` from `f(a, b)`,\n  `text`.\n\nAnswers:\n- [held], [posted] It is there.\n\nFailure:\n- [failed] Dropped.\n")
        self.part("outbound", OUTBOUND + send.replace("`f(a, b)`", "`item, owner`"))
        self.passes()
        self.assertNotIn("Notice", self.check("spec"))
        self.part("outbound", OUTBOUND + send.replace("`to` from `f(a, b)`,\n  `text`", "`to` from `text`"))
        self.finds("/outbound/post: input text of /mail/api/post is given neither by the request nor by the call")
        self.part("outbound", OUTBOUND + send.replace("`f(a, b)`", "`x`").replace("[held], ", ""))
        self.finds("/outbound/post/held is missing: each case of /mail/operations/post")
        self.part("outbound", OUTBOUND + send.replace("`f(a, b)`", "`x`").replace("[held]", "[gone]"))
        self.finds("/outbound/post/gone is no case of /mail/operations/post")
        self.part("outbound", OUTBOUND + send.replace("`f(a, b)`", "`x`"), PAGE)
        self.finds("/outbound/post: /mail/api/post is a call of its own part: it runs /mail/operations/post")

    # the places

    def test_every_domain_cites_the_technical_of_common_which_cites_none(self):
        self.write("docs/boards/technical.md", "# Boards: technical\n\nConventions:\n- As /common/technical/general says.\n")
        self.passes()
        self.write("docs/boards/technical.md", "# Boards: technical\n\nConventions:\n- As /api/rename says.\n")
        self.finds("/api/rename: no domain depends on the top level")
        self.write("docs/boards/technical.md", f"# Boards: technical\n\nRuns on:\n- {SERVER}\n")
        self.finds("Runs on: is no clause of the anonymous section of technical")
        self.assertIn("/boards/operations: /common is the root, and cites no other domain",
                      self.technical("Carries what is shown.\n", "Carries what /boards/operations gives.\n"))

    def test_several_interfaces_of_a_kind(self):
        for name in ("api", "ui"):
            (self.root / f"docs/{name}.md").unlink()
        first, second = API.split("## Clean up")
        self.part("api-public", first.replace("App: api", "App: api-public"))
        head = "# App: api-job\n\nFormat:\n- Exit codes.\n\n"
        self.part("api-job", head + "## Clean up" + second)
        self.check("spec")
        self.write("tests/test_api.py", "# /api-public/rename/owner\n# /api-job/clean-up-sessions/cleaned\n")
        self.assertNotIn("does not resolve", self.check("tests", code=1))
        # the anonymous section of one does not answer for the other
        self.part("api-job", head + "## Clean up" + second + "\n## Rename" + first.split("## Rename")[1])
        self.assertIn("/api-job/rename/unauthenticated is missing", self.check("spec", code=1))
        self.part("api-job", head.replace("api-job", "api") + "## Clean up" + second)
        self.assertIn("the title is not `# App: api-job`", self.check("spec", code=1).replace("<software>", "App"))
        (self.root / "docs/api-job.md").unlink()
        self.part("api", head.replace("api-job", "api") + "## Clean up" + second)
        self.assertIn("/api and /api-public: with several interfaces of a kind", self.check("spec", code=1))

    def test_an_operation_cites_no_named_interface(self):
        self.part("api-public", API.replace("App: api", "App: api-public"))
        self.write("docs/boards/operations.md", IF_BOARDS.replace(
            "When no item has `id`.", "When no item has `id`, as /api-public/rename/unknown says."))
        self.assertIn("/api-public/rename/unknown: an operation never cites an interface", self.check("spec", code=1))

    def test_a_named_folder(self):
        for name in ("api", "ui"):
            (self.root / f"docs/{name}.md").unlink()
        head, rest = API.split("## Rename\n")
        rename, clean = rest.split("## Clean up sessions\n")
        self.part("_api-web/general", head.replace("App: api", "App: general"))
        self.write("docs/_api-web/rename.md", "# App: Rename\n" + rename)
        self.write("docs/_api-web/clean-up-sessions.md", "# App: Clean up sessions\n" + clean)
        self.map("_api-web", "general", "rename", "clean-up-sessions")
        self.assertIn("All checks pass.", self.check("spec"))


PROTOCOLS = """# App: protocols

## Keep tasks

Two requests at once.

Goal:
- Both tasks are kept.

How:
- /operations/add waits for the others.

Breaks:
- [both-read] Two read before either writes: the wait prevents it.
- The server stops. Accepted: the task is typed again.
"""


class Protocols(Project):

    def setUp(self):
        super().setUp()
        self.write("docs/protocols.md", PROTOCOLS)

    def test_a_protocol_in_its_form_passes(self):
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("/protocols/keep-tasks/both-read has no test", self.check("tests", code=1))

    def test_a_protocol_has_its_goal_and_how(self):
        self.write("docs/protocols.md", PROTOCOLS.replace("How:\n- /operations/add waits for the others.\n\n", ""))
        self.assertIn("/protocols/keep-tasks: a protocol has How:", self.check("spec", code=1))

    def test_only_a_break_is_tagged(self):
        self.write("docs/protocols.md", PROTOCOLS.replace("- Both", "- [both] Both"))
        self.assertIn("[both]: only a break, an item of Breaks:, is tagged", self.check("spec", code=1))


SECURITY = """# App: security

Assets:
- Tasks: the tasks.

Actors:
- Attacker: anyone on the internet.

## Page

Exposes:
- The tasks, for anyone.

Threats:
- [!read] An attacker reads the tasks.
  - Mitigated: tasks are private.
    - /operations/add
  - Accepted: the count of tasks, as /security/page/read says.
"""


class Security(Project):
    """security.md: its clauses, its boundaries, its citations and its coverage."""

    def setUp(self):
        super().setUp()
        self.write("docs/security.md", SECURITY)

    def test_a_threat_model_in_its_form_passes(self):
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))

    def test_the_clauses_keep_their_order(self):
        self.write("docs/security.md", SECURITY.replace("Assets:\n- Tasks: the tasks.\n\n", "").replace(
            "Actors:\n- Attacker: anyone on the internet.\n", "Actors:\n- Attacker: anyone.\n\nAssets:\n- Tasks: the tasks.\n"))
        self.assertIn("Assets: comes before Actors:", self.check("spec", code=1))

    def test_without_an_asset_there_is_nothing_else(self):
        self.write("docs/security.md", NO_ASSETS)
        self.assertIn("All checks pass.", self.check("spec"))
        for more in ("- Tasks: the tasks.\n", "\nActors:\n- Thief: a thief.\n", "\n## Inbox\n\nExposes:\n- Mail, for all.\n"):
            self.write("docs/security.md", NO_ASSETS + more)
            self.assertIn("/security: with the asset None, there is no other asset", self.check("spec", code=1))

    def test_a_ruling_cites_no_definition(self):
        self.write("docs/operations.md", OPERATIONS.replace("Cases:", "Definitions:\n- [late] `late(d: date): boolean`: "
                   "`d` is past.\n\nCases:"))
        self.write("docs/security.md", SECURITY.replace("- /operations/add\n", "- /operations/add/late\n"))
        self.assertIn("/operations/add/late: a ruling cites statements, not a definition", self.check("spec", code=1))

    def test_a_threat_is_under_a_boundary(self):
        self.write("docs/security.md", SECURITY + "\n## Inbox\n\nThreats:\n- [!mail] Reads mail.\n")
        self.assertIn("## Inbox: a boundary has Exposes:, or is one of a domain /security depends on",
                      self.check("spec", code=1))
        self.write("docs/security.md", SECURITY.replace("Actors:\n- Attacker: anyone on the internet.\n",
                                                        "Actors:\n- [x] Attacker: anyone on the internet.\n"))
        self.assertIn("[x]: a threat is an item of Threats: in the section of its boundary",
                      self.check("spec", code=1))

    def test_assets_and_actors_have_a_name(self):
        self.write("docs/security.md", SECURITY.replace("- Tasks: the tasks.", "- The tasks."))
        self.assertIn("Assets: an item is `<name>: <text>`", self.check("spec", code=1))
        self.write("docs/security.md", SECURITY.replace(
            "- Attacker: anyone on the internet.", "- Attacker: anyone on\n  the internet.\n- attacker: a thief."))
        self.assertIn("Actors: attacker is named twice", self.check("spec", code=1))

    def test_trust_is_in_an_actor(self):
        trust = SECURITY.replace("\n## Page", "\nTrust:\n- {}: every asset.\n\n## Page")
        self.write("docs/security.md", trust.format("Attacker"))
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/security.md", trust.format("Admin"))
        self.assertIn("Trust: Admin is no actor of Actors:", self.check("spec", code=1))

    def test_trust_may_be_in_an_actor_of_a_domain_depended_on(self):
        self.domain("users")
        self.write("docs/users/model.md", USERS_MODEL)
        self.domain("tasks", "users")
        self.write("docs/tasks/model.md", TASKS_MODEL)
        self.write("docs/users/security.md", "# Users: security\n\nActors:\n- Admin: runs it.\n")
        self.write("docs/tasks/security.md", "# Tasks: security\n\nTrust:\n- Admin: every asset.\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/tasks/security.md", "# Tasks: security\n\nActors:\n- Guest: anyone.\n")
        self.write("docs/users/security.md", "# Users: security\n\nTrust:\n- Guest: every asset.\n")
        self.assertIn("Trust: Guest is no actor of Actors:", self.check("spec", code=1))

    def test_a_threat_has_its_tag_and_its_ruling(self):
        ruling = SECURITY[SECURITY.index("  - Mitigated:"):]
        both = "[read]: a threat has Mitigated:, Accepted:, or both in this order"
        self.write("docs/security.md", SECURITY.replace(ruling, ""))
        self.assertIn(both, self.check("spec", code=1))
        self.write("docs/security.md", SECURITY.replace(ruling, "  - Accepted: all.\n  - Mitigated: no.\n"))
        self.assertIn(both, self.check("spec", code=1))
        self.write("docs/security.md", SECURITY.replace("    - /operations/add\n", ""))
        self.assertIn("Mitigated: cites the statements that mitigate it", self.check("spec", code=1))
        self.write("docs/security.md", SECURITY.replace("- [!read] An", "- An"))
        self.assertIn("Threats: a threat has a tag", self.check("spec", code=1))

    def test_a_ruling_cites_statements_never_a_threat(self):
        self.write("docs/security.md", SECURITY.replace("    - /operations/add", "    - /security/page/read"))
        self.assertIn("/security/page/read: a ruling cites statements, never a threat",
                      self.check("spec", code=1))

    def test_a_threat_follows_the_rule_of_the_tests(self):
        self.write("docs/security.md", SECURITY.replace("[!read]", "[read]"))
        self.assertIn("/security/page/read has no test", self.check("tests", code=1))
        self.write("tests/test_abuse.py", "# /security/page/read\n")
        self.assertIn("All checks pass.", self.check("tests"))
        self.write("docs/security.md", SECURITY)
        self.assertIn("tests/test_abuse.py:1: /security/page/read is tagged !, cited by no test; if this test "
                      "checks it, drop the !, else cite its section, /security/page", self.check("tests", code=1))
        self.write("tests/test_abuse.py", "# /security/page\n")
        self.assertIn("All checks pass.", self.check("tests"))

    def test_a_setup_cites_the_section_of_a_technical_rule(self):
        self.write("docs/common/technical.md", TECHNICAL.replace(
            "Test levels:", "Conventions:\n- [!hashed] Passwords are hashed.\n\nTest levels:", 1))
        self.write("tests/conftest.py", "import os\n# Cheap hashing (/common/technical/general/hashed).\n")
        self.assertIn("tests/conftest.py:2: /common/technical/general/hashed: no test cites a technical rule; "
                      "to explain a setup, cite its section, /common/technical/general", self.check("tests", code=1))
        self.write("tests/conftest.py", "import os\n# Cheap hashing (/common/technical/general).\n")
        self.assertIn("All checks pass.", self.check("tests"))

    def test_a_domain_has_its_own_threat_model(self):
        self.domain("users")
        self.write("docs/users/model.md", USERS_MODEL)
        self.domain("tasks", "users")
        self.write("docs/tasks/model.md", TASKS_MODEL)
        self.write("docs/users/security.md", "# Users: security\n\n## Sign-in\n\n"
                   "Exposes:\n- The accounts, for anyone.\n")
        self.write("docs/tasks/security.md", "# Tasks: security\n\n## Sign-in\n\nThreats:\n"
                   "- [!steal] An attacker reads another user's tasks.\n  - Mitigated: by user.\n"
                   "    - /users/model/user\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/users/security.md", "# Users: security\n\n## Page\n\nThreats:\n"
                   "- [!t] Reads.\n  - Mitigated: tasks.\n    - /tasks/model\n")
        out = self.check("spec", code=1)
        self.assertIn("## Page: a boundary has Exposes:, or is one of a domain /users/security depends on", out)
        self.assertIn("/tasks/model: /users does not declare /tasks", out)
        self.assertIn("## Sign-in: a boundary has Exposes:, or is one of a domain /tasks/security depends on", out)


SCENARIOS = """# App: scenarios

## First task

Start:
- The list is empty.

Steps:
1. The user adds "buy milk".
2. The list shows "buy milk".

## Reading

Plays:
- /security/page/read

Start:
- The list holds "buy milk".

Steps:
1. An attacker requests the list.
2. It is refused.
"""


class Scenarios(Project):
    """scenarios.md: Plays:, numbered steps, no tags, and the coverage
    of the threats a scenario plays."""

    def setUp(self):
        super().setUp()
        self.write("docs/security.md", SECURITY.replace("[!read]", "[read]"))
        self.write("docs/scenarios.md", SCENARIOS)
        self.write("tests/test_e2e.py", "# /scenarios/first-task\n# /scenarios/reading\n")

    def test_scenarios_in_their_form_pass(self):
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))

    def test_the_steps_are_numbered(self):
        self.write("docs/scenarios.md", SCENARIOS.replace("1. The user", "- The user"))
        self.assertIn("First task: the steps are a numbered list", self.check("spec", code=1))

    def test_a_scenario_has_steps(self):
        self.write("docs/scenarios.md", SCENARIOS.replace(
            "Steps:\n1. The user adds \"buy milk\".\n2. The list shows \"buy milk\".\n", ""))
        self.assertIn("First task: a scenario has Steps:", self.check("spec", code=1))

    def test_a_scenario_has_no_tags(self):
        self.write("docs/scenarios.md", SCENARIOS.replace("1. The user", "1. [add] The user"))
        self.assertIn("[add]: a scenario has no tags", self.check("spec", code=1))

    def test_plays_comes_first(self):
        self.write("docs/scenarios.md", SCENARIOS.replace(
            "Plays:\n- /security/page/read\n\nStart:\n- The list holds \"buy milk\".\n",
            "Start:\n- The list holds \"buy milk\".\n\nPlays:\n- /security/page/read\n"))
        self.assertIn("Plays: comes before Start:", self.check("spec", code=1))

    def test_plays_cites_threats_tagged_without_bang(self):
        self.write("docs/scenarios.md", SCENARIOS.replace(
            "- /security/page/read\n", "- /security/page/read\n- /operations/add\n"))
        self.assertIn("/operations/add: Plays: cites a threat", self.check("spec", code=1))
        self.write("docs/scenarios.md", SCENARIOS)
        self.write("docs/security.md", SECURITY)
        self.assertIn("/security/page/read: a threat a scenario plays has a test; drop the ! of its tag",
                      self.check("spec", code=1))

    def test_a_played_threat_is_mitigated(self):
        self.write("docs/security.md", SECURITY.replace("[!read]", "[read]").replace(
            "  - Mitigated: tasks are private.\n    - /operations/add\n", ""))
        self.assertIn("/security/page/read: a threat a scenario plays has Mitigated:; nothing stops this one",
                      self.check("spec", code=1))

    def test_a_played_threat_is_covered_by_the_scenario_test(self):
        self.write("tests/test_e2e.py", "# /scenarios/first-task\n")
        out = self.check("tests", code=1)
        self.assertIn("scenario /scenarios/reading has no test", out)
        self.assertIn("/security/page/read has no test", out)

    def test_a_folder_of_scenarios(self):
        (self.root / "docs/scenarios.md").unlink()
        first, reading = SCENARIOS.split("## First task\n", 1)[1].split("## Reading\n")
        self.map("_scenarios", "first-task", "reading")
        self.write("docs/_scenarios/first-task.md", "# App: First task\n" + first)
        self.write("docs/_scenarios/reading.md", "# App: Reading\n" + reading)
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))


PERFORMANCE = """# App: performance

Sizes:
- /model/task: 10000 per user, after 5 years.
- An imported file: up to 10 MB.

Measured:
- On the server, from the request received to the end of its answer,
  on 4 cores, at the sizes above.

Response times:
- [!export] The export of the tasks: at most 5 s.
- [!pages] Every other page and call: at most 300 ms.
"""


class Performance(Project):
    """performance.md: where it lives, its clauses, its tags and its coverage."""

    def setUp(self):
        super().setUp()
        self.write("docs/model.md", "# App: model\n\n## State\n\nState:\n- `tasks: set of /model/task`\n\n"
                   "## Task\n\nEntity:\n- `title: string`\n")
        self.write("docs/operations.md", OPERATIONS.replace("## Add", "Initial state:\n- [!empty] No task.\n\n## Add"))
        self.write("docs/performance.md", PERFORMANCE)

    def test_sizes_and_response_times_in_their_form_pass(self):
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))

    def test_the_clauses_keep_their_order(self):
        self.write("docs/performance.md", PERFORMANCE.replace("Sizes:", "Points:"))
        self.assertIn("Points: is no clause of the anonymous section of performance", self.check("spec", code=1))
        self.write("docs/performance.md", "# App: performance\n\nResponse times:\n- [!all] All: 1 s.\n\n"
                   "Sizes:\n- /model/task: 10.\n")
        self.assertIn("Sizes: comes before Response times:", self.check("spec", code=1))

    def test_the_clauses_that_are_required(self):
        for word in ("Sizes", "Measured", "Response times"):
            start = PERFORMANCE.index(word + ":")
            end = PERFORMANCE.find("\n\n", start)
            self.write("docs/performance.md", PERFORMANCE[:start] + (PERFORMANCE[end + 2:] if end > 0 else ""))
            self.assertIn(f"/performance has no {word}:", self.check("spec", code=1))
        self.write("docs/performance.md", PERFORMANCE.replace("\nResponse times:", "- On a phone.\n\nResponse times:"))
        self.assertIn("/performance: Measured: has one item", self.check("spec", code=1))

    def test_the_sizes_are_of_sections_of_a_model(self):
        self.write("docs/performance.md", PERFORMANCE.replace("- An imported file", "- /operations/add"))
        self.assertIn("/operations/add: a path of Sizes: is of a section of model.md", self.check("spec", code=1))

    def test_a_domain_with_a_state_has_its_initial_one(self):
        self.write("docs/operations.md", OPERATIONS)
        self.assertIn("docs/operations.md:1: /operations has no Initial state:", self.check("spec", code=1))

    def test_only_a_limit_is_tagged_and_each_is(self):
        self.write("docs/performance.md", PERFORMANCE.replace("- /model/task", "- [tasks] /model/task")
                   .replace("[!export] ", ""))
        out = self.check("spec", code=1)
        self.assertIn("[tasks]: only a limit of Response times: is tagged", out)
        self.assertIn("a limit of Response times: is tagged", out)

    def test_a_limit_is_on_a_page_or_a_call(self):
        self.write("docs/performance.md", PERFORMANCE.replace("The export of the tasks", "/model/task"))
        self.assertIn("/model/task: an item of Response times: is on a page or a call", self.check("spec", code=1))

    def test_a_path_is_in_one_limit(self):
        self.write("docs/ui.md", "# App: ui\n\n## Page List\n\nRoute:\n- `/`\n\nView:\n1. [title] The title.\n")
        once = PERFORMANCE.replace("The export of the tasks", "/ui/page-list")
        self.write("docs/performance.md", once)
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/performance.md", once + "- [!list] /ui/page-list: at most 1 s.\n")
        self.assertIn("/ui/page-list is in two limits", self.check("spec", code=1))

    def test_the_load_is_on_pages_and_calls(self):
        self.write("docs/ui.md", "# App: ui\n\n## Page List\n\nRoute:\n- `/`\n\nView:\n1. [title] The title.\n\n"
                   "### show\n\nOn:\n- arrival\n\nDoes:\n- ./title empty\n")
        load = PERFORMANCE.replace("Measured:", "Load:\n- /ui/page-list: 5 at the same moment.\n\nMeasured:")
        self.write("docs/performance.md", load)
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/performance.md", load.replace("page-list:", "page-list/show:"))
        self.assertIn("/ui/page-list/show: an item of Load: is on a page or a call", self.check("spec", code=1))
        self.write("docs/performance.md", load.replace("- /ui/page-list:", "- [load] /ui/page-list:"))
        self.assertIn("[load]: only a limit of Response times: is tagged", self.check("spec", code=1))

    def test_a_limit_follows_the_rule_of_the_tests(self):
        self.write("docs/performance.md", PERFORMANCE.replace("[!pages]", "[pages]"))
        self.assertIn("/performance/general/pages has no test", self.check("tests", code=1))
        self.write("tests/test_speed.py", "# /performance/general/pages\n")
        self.assertIn("All checks pass.", self.check("tests"))

    def test_it_is_at_the_top_level_only(self):
        self.domain("users")
        self.write("docs/users/model.md", USERS_MODEL)
        self.write("docs/users/performance.md", "# Users: performance\n\nSizes:\n- /users/model/user: 10.\n")
        self.assertIn("/users/performance: performance.md is at the top level only",
                      self.check("spec", code=1))


CONTENTS = """# App: contents

Constraints:
- Informal, with no technical terms.

## Help

Goal:
- The visitor understands how a task is added.
- The manager knows how to remove one.

Constraints:
- At most ten lines.
"""


class Contents(Project):
    """contents.md: its sections, no tags, every text cited; _contents/."""

    def setUp(self):
        super().setUp()
        self.write("docs/contents.md", CONTENTS)
        self.write("docs/notes.md", "# Notes\n\nText: /contents/help.\n")

    def test_texts_in_their_form_pass(self):
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_text_no_document_cites(self):
        self.write("docs/notes.md", "# Notes\n\nNothing.\n")
        self.assertIn("/contents/help: no document cites this text", self.check("spec", code=1))

    def test_a_text_has_its_goal(self):
        self.write("docs/contents.md", CONTENTS.replace("Goal:\n", "Aims:\n"))
        out = self.check("spec", code=1)
        self.assertIn("/contents/help: a text has Goal:", out)
        self.assertIn("Aims: is no clause of a section of contents", out)

    def test_no_general_and_no_tags(self):
        self.write("docs/contents.md", "# App: contents\n\n## Help\n\nGoal:\n- Adds a task.\n\n"
                   "## General\n\nConstraints:\n- [tone] Informal.\n")
        out = self.check("spec", code=1)
        self.assertIn("a ## named General", out)
        self.assertIn("[tone]: contents.md has no tags", out)

    def test_a_contents_folder(self):
        (self.root / "docs/contents.md").unlink()
        self.write("docs/_contents/README.md", "# App: contents index\n\nSections:\n- [General](general.md)\n"
                   "- [Help](help.md)\n")
        self.write("docs/_contents/general.md", "# App: general\n\nConstraints:\n- Informal.\n")
        self.write("docs/_contents/help.md", "# App: Help\n\nGoal:\n- The visitor adds a task.\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/notes.md", "# Notes\n\nNothing.\n")
        self.assertIn("/contents/help: no document cites this text", self.check("spec", code=1))


class LocalNames(Project):
    """A local name stands in backticks or in the quotes of a displayed text."""

    def test_in_backticks_or_quotes_pass(self):
        self.write("docs/notes.md", "# Notes\n\n- A new `<session>`.\n"
                   '- Shows "No task <number>.".\n- Shows “Hello <name>”.\n'
                   '- Shows "a text wrapping\n  onto <line>".\n\n'
                   "```\nfree <code>\n```\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_bare_local_name(self):
        self.write("docs/notes.md", "# Notes\n\n- A new <session>.\n")
        self.assertIn("[local-names] docs/notes.md:3: <session> stands in backticks",
                      self.check("spec", code=1))

    def test_a_quote_ends_at_a_blank_line(self):
        self.write("docs/notes.md", '# Notes\n\n- An open "quote.\n\n- A new <session>.\n')
        self.assertIn("<session> stands in backticks", self.check("spec", code=1))


class FileOrFolder(Project):
    """A document is a file or a folder of its kind, never both."""

    def test_design_md_and_design_folder(self):
        self.write("docs/design.md", "# App: design\n\nLook:\n- The system font.\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/ui.md", "# App: ui\n\n## Page Board\n\nRoute:\n- `/`\n\nView:\n1. [title] The title.\n")
        self.write("docs/_design/page-board.html", "<p>Board</p>\n")
        self.assertIn("design.md and _design/: a file or a folder, never both",
                      self.check("spec", code=1))
        (self.root / "docs/design.md").unlink()
        self.write("docs/_design/general.md", "# App: general\n\nLook:\n- The system font.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_general_file_of_design_has_the_form_of_design_md(self):
        self.write("docs/_design/general.md", "# App: design\n\nStatements:\n- As /model/nothing.\n\nRules:\n- Y.\n")
        out = self.check("spec", code=1)
        self.assertIn("the title is not `# <software>: general`", out)
        self.assertIn("Rules: is no clause of the anonymous section of design; its clauses: Look, Statements", out)
        self.assertIn("/model/nothing", out)

    def test_the_rest_of_design_is_not_read(self):
        for name in ("notes.md", "ui-admin/general.md"):
            self.write(f"docs/_design/{name}", "Free, as /model/nothing.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_look_rules_are_under_look(self):
        self.write("docs/design.md", "# App: design\n\nRules:\n- The system font.\n")
        self.assertIn("Rules: is no clause of the anonymous section of design; its clauses: Look",
                      self.check("spec", code=1))

    def test_any_kind_may_be_a_folder(self):
        (self.root / "docs/operations.md").unlink()
        self.map("_operations", "general", "add")
        self.write("docs/_operations/general.md", "# App: general\n\nInitial state:\n- [!empty] No task.\n")
        self.write("docs/_operations/add.md", OPERATIONS.replace("# App: operations\n\n## Add", "# App: Add"))
        self.write("docs/notes.md", "# Notes\n\nSee /operations/general/empty.\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))
        self.write("docs/operations.md", OPERATIONS)
        self.assertIn("operations.md and _operations/: a file or a folder, never both",
                      self.check("spec", code=1))


class Form(Project):
    """The form every document shares: its title, its clauses, no table."""

    def test_the_title_follows_the_path(self):
        self.write("docs/operations.md", OPERATIONS.replace("# App: operations", "# Operations"))
        self.assertIn("the title is not `# <software>: operations`", self.check("spec", code=1))
        self.write("docs/operations.md", OPERATIONS)
        self.write("docs/tasks/README.md", readme("tasks").replace("# Tasks:", "# Jobs:"))
        self.assertIn("the title is not `# Tasks: index`", self.check("spec", code=1))

    def test_the_top_level_has_one_name(self):
        self.write("docs/operations.md", OPERATIONS.replace("# App:", "# Tool:"))
        self.assertIn("the top level is named Tool here, App elsewhere", self.check("spec", code=1))

    def test_the_index_starts_with_its_description(self):
        self.write("docs/README.md", README.replace("Non-goals:\n- Sharing.\n\n", ""))
        self.assertIn("the top-level README.md has Non-goals:", self.check("spec", code=1))
        self.write("docs/README.md", README.replace("Keeps the tasks of one user.\n\n", ""))
        self.assertIn("the top-level README.md starts with a description", self.check("spec", code=1))
        self.write("docs/README.md", README.replace("Keeps the tasks of one user.", "Purpose:\n- Tasks."))
        self.assertIn("Purpose: is no clause of the anonymous section of readme", self.check("spec", code=1))

    def test_a_section_may_start_with_a_description(self):
        def described(text):
            self.write("docs/operations.md", OPERATIONS.replace("## Add\n", f"## Add\n\n{text}\n"))
            return self.check("spec", code=None)
        self.assertIn("All checks pass.", described("Adds a task,\non one more line."))
        self.assertIn("a description is one paragraph", described("Adds a task.\n\nAt the end."))
        self.assertIn("a list outside a clause", described("Adds a task.\n\n- At the end."))
        self.assertIn("a tag in a description", described("[more] Adds a task."))
        self.write("docs/operations.md", OPERATIONS + "\nThe end.\n")
        self.assertIn("a description comes before the clauses", self.check("spec", code=1))
        self.write("docs/operations.md", OPERATIONS.replace("# App: operations\n", "# App: operations\n\nThe tasks.\n"))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_section_has_a_clause(self):
        self.write("docs/scenarios.md", "# App: scenarios\n\n## Empty\n\nOnly words.\n")
        self.assertIn("section Empty has no clause", self.check("spec", code=1))

    def test_a_clause_is_followed_by_a_list(self):
        self.write("docs/operations.md", OPERATIONS.replace("Cases:\n", "Inputs:\n\nCases:\n"))
        self.assertIn("Inputs: has no list", self.check("spec", code=1))

    def test_a_clause_is_once_in_a_section(self):
        self.write("docs/operations.md", OPERATIONS + "\nCases:\n- [other] Effect: a new task.\n")
        self.assertIn("Cases: twice in this section", self.check("spec", code=1))

    def test_statements_end_any_section(self):
        self.write("docs/operations.md", OPERATIONS.replace("## Add", "Statements:\n- [!order] X.\n\n## Add")
                   + "\nStatements:\n- [more] Y.\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("/operations/add/more has no test", self.check("tests", code=1))
        self.write("docs/operations.md", OPERATIONS.replace("Cases:", "Statements:\n- Y.\n\nCases:"))
        self.assertIn("Cases: comes before Statements:", self.check("spec", code=1))
        self.write("docs/operations.md", OPERATIONS + "\nStatements:\n")
        self.assertIn("Statements: has no list", self.check("spec", code=1))
        self.write("docs/operations.md", OPERATIONS)
        event = "\n### show\n\nOn:\n- arrival\n\nDoes:\n- ./title shows x\n"
        page = "# App: ui\n\nStatements:\n- [!lang] In English.\n\n## Page List\n\nRoute:\n- `/`\n\nView:\n1. [title] The title.\n"
        self.write("docs/ui.md", page + "\nStatements:\n- [once] Shown once.\n" + event)
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/ui.md", page + event + "\nStatements:\n- Y.\n")
        self.assertIn("Statements: is no clause of an event of ui", self.check("spec", code=1))

    def test_statements_of_a_model_and_of_technical(self):
        self.write("docs/model.md", "# App: model\n\n## Empty\n\nStores nothing.\n\n## Title\n\nSubset of:\n- `string`\n\n"
                   "Statements:\n- [short] It is short.\n")
        self.write("docs/technical.md", "# App: technical\n\nStatements:\n- [!x] Y.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_items_of_a_condition_have_no_tag(self):
        text = "# App: operations\n\n## Add\n\nCases:\n- [adds] When all of:\n  - [full] the list is full;\n  - it is late.\n"
        self.write("docs/operations.md", text)
        self.assertIn('docs/operations.md:7: [full]: an item of "any of:" or "all of:" has no tag', self.check("spec", code=1))
        self.write("docs/operations.md", text.replace("[full] ", ""))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_top_level_declares_every_domain(self):
        self.write("docs/tasks/README.md", readme("tasks"))
        self.assertIn("docs/README.md:1: the top level does not declare /tasks: it declares every domain",
                      self.check("spec", code=1))
        self.domain("tasks")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_an_index_lists_the_documents_of_its_domain(self):
        self.write("docs/README.md", README.replace("- [operations.md](operations.md): operations.md.\n", ""))
        self.assertIn("docs/README.md:1: Documents: does not list operations.md", self.check("spec", code=1))
        self.write("docs/README.md", README)
        self.domain("tasks")
        self.write("docs/tasks/operations.md", OPERATIONS.replace("App", "Tasks"))
        self.write("tests/test_add.py", TEST)
        self.assertIn("All checks pass.", self.check("spec"))
        (self.root / "docs/tasks/README.md").unlink()
        self.assertIn("no root: /common, /tasks (no README.md) declare no domain", self.check("spec", code=1))

    def test_an_index_lists_the_mockups(self):
        self.write("docs/ui.md", "# App: ui\n\n## Page Board\n\nRoute:\n- `/`\n\nView:\n1. [title] The title.\n")
        self.write("docs/_design/page-board.html", "<p>Board</p>\n")
        self.write("docs/_design/samples/any.html", "<p>Shared</p>\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/README.md", README.replace("- [_design/](_design/): _design/.\n", ""))
        self.assertIn("Documents: does not list _design/", self.check("spec", code=1))
        self.write("docs/README.md", README)
        self.write("docs/_design/page-bord.html", "<p>Board</p>\n")
        self.assertIn("docs/_design/page-bord.html:0: a mockup has the name of a section of /ui", self.check("spec", code=1))
        (self.root / "docs/_design/page-bord.html").unlink()
        self.write("docs/_design/ui-admin/page-board.html", "<p>Board</p>\n")
        self.assertIn("a mockup has the name of a section of /ui-admin", self.check("spec", code=1))

    def test_a_domain_has_not_the_name_of_a_document(self):
        for name in ("model", "api-worker"):
            self.write(f"docs/{name}/README.md", readme(name))
            self.assertIn(f"the domain /{name} has the name of a document", self.check("spec", code=1))
            (self.root / f"docs/{name}/README.md").unlink()
        self.domain("models")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_no_table_and_no_heading_three(self):
        self.write("docs/operations.md", OPERATIONS + "\n| a | b |\n|---|---|\n"
                   "\n### Group\n")
        out = self.check("spec", code=1)
        self.assertIn("a table; write a list", out)
        self.assertIn("a ### heading; only an event of ui.md is a sub-section", out)

    def test_an_operation_has_cases(self):
        self.write("docs/operations.md", OPERATIONS + "\n## Remove\n\nRemoves.\n")
        self.assertIn("operation Remove has no Cases:", self.check("spec", code=1))

    def test_the_initial_state_is_in_the_anonymous_section(self):
        self.write("docs/operations.md", OPERATIONS.replace(
            "# App: operations\n", "# App: operations\n\nInitial state:\n- [empty] No task.\n"))
        self.write("tests/test_add.py", TEST + "# /operations/general/empty\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))


MIGRATIONS = """# Users: migrations

## Name trim

Earlier:
- names may have blank characters at their ends.

Cases:
- [!trimmed] Effect: each user's name becomes its trimmed form.

## Name lines

After:
- /users/migrations/name-trim

Earlier:
- names may hold line breaks.

Cases:
1. [!blank] When a name holds only line breaks:
   - Effect: it becomes `Jane Doe`.
2. [!lines] Otherwise:
   - Effect: each line break of a name becomes one space.
"""


class Migrations(Project):
    """migrations.md: where it lives, the form of a migration, After:."""

    def setUp(self):
        super().setUp()
        self.domain("users")
        self.write("docs/users/model.md", USERS_MODEL)
        self.write("docs/users/migrations.md", MIGRATIONS)

    def test_migrations_in_their_form_pass(self):
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_case_follows_the_rule_of_the_tests(self):
        self.write("docs/users/migrations.md", MIGRATIONS.replace("[!trimmed]", "[trimmed]"))
        self.assertIn("/users/migrations/name-trim/trimmed has no test", self.check("tests", code=1))

    def test_it_lives_next_to_a_model(self):
        self.domain("tasks")
        self.write("docs/tasks/migrations.md", "# Tasks: migrations\n\n## Titles\n\nEarlier:\n- x.\n\n"
                   "Cases:\n- [!t] Effect: y.\n")
        self.assertIn("/tasks/migrations: migrations.md is next to a model.md", self.check("spec", code=1))

    def test_after_earlier_and_cases_in_order(self):
        self.write("docs/users/migrations.md", MIGRATIONS.replace(
            "After:\n- /users/migrations/name-trim\n\nEarlier:\n- names may hold line breaks.\n",
            "Earlier:\n- names may hold line breaks.\n\nAfter:\n- /users/migrations/name-trim\n").replace(
            "Earlier:\n- names may have blank characters at their ends.\n\n", ""))
        out = self.check("spec", code=1)
        self.assertIn("/users/migrations/name-lines: After:, Earlier:, then Cases:, in this order", out)
        self.assertIn("/users/migrations/name-trim has no Earlier:", out)

    def test_cases_in_the_form_of_operations_without_inputs_nor_results(self):
        self.write("docs/users/migrations.md", MIGRATIONS.replace(
            "Cases:\n- [!trimmed] Effect: each user's name becomes its trimmed form.",
            "Inputs:\n- `at: time`\n\nCases:\n- [!trimmed] Effect: names trimmed.\n"
            "  Result: `n: integer`, the count.").replace("2. [!lines] Otherwise:", "2. [!lines]"))
        out = self.check("spec", code=1)
        self.assertIn("/users/migrations/name-trim: a migration has no Inputs:", out)
        self.assertIn("/users/migrations/name-trim/trimmed: a migration has no Result:", out)
        self.assertIn("/users/migrations/name-lines/lines: its first item is - When all of:", out)

    def test_a_migration_calls_nothing(self):
        self.write("docs/users/migrations.md", MIGRATIONS.replace(
            "its trimmed form.", "`trimmed(lower(name))`.").replace(
            "names may hold line breaks.", "names were `cut(name,\n  60)`."))
        out = self.check("spec", code=1)
        self.assertIn("/users/migrations/name-trim: a migration calls no definition, not `trimmed(...)`", out)
        self.assertIn("/users/migrations/name-lines: a migration calls no definition, not `cut(...)`", out)
        self.assertEqual(out.count("[migrations]"), 2)

    def test_a_migration_runs_no_operation(self):
        self.write("docs/users/operations.md", "# Users: operations\n\n## Trim\n\nCases:\n- [!trims] Effect: trimmed.\n")
        self.write("docs/users/migrations.md", MIGRATIONS.replace(
            "Effect: each user's name becomes its trimmed form.", "Effect: runs\n  /users/operations/trim.").replace(
            "Effect: it becomes `Jane Doe`.", "Effect:\n     - runs /users/operations/trim"))
        out = self.check("spec", code=1)
        for case in ("name-trim/trimmed", "name-lines/blank"):
            self.assertIn(f"/users/migrations/{case}: a migration runs no operation, not /users/operations/trim;", out)

    def test_a_migration_has_no_unspecified_case(self):
        self.write("docs/users/migrations.md", MIGRATIONS.replace(
            "holds only line breaks:\n   - Effect: it becomes `Jane Doe`.", "holds only line breaks: unspecified."))
        self.assertIn("/users/migrations/name-lines/blank: a migration has no unspecified case",
                      self.check("spec", code=1))

    def test_after_cites_migrations_with_no_cycle(self):
        self.write("docs/users/migrations.md", MIGRATIONS.replace(
            "## Name trim\n\n", "## Name trim\n\nAfter:\n- /users/migrations/name-lines\n\n").replace(
            "- /users/migrations/name-trim\n", "- /users/migrations/name-trim\n- /users/model/user\n"))
        out = self.check("spec", code=1)
        self.assertIn("/users/model/user: After: cites only migrations", out)
        self.assertIn("After: cycle: /users/migrations/name-lines -> /users/migrations/name-trim "
                      "-> /users/migrations/name-lines", out)

    def test_only_the_first_migration_has_no_after_of_its_domain(self):
        self.write("docs/users/migrations.md", MIGRATIONS.replace(
            "After:\n- /users/migrations/name-trim\n\n", ""))
        self.assertIn("/users: only the first migration cites none of its domain in After:; "
                      "here /users/migrations/name-trim, /users/migrations/name-lines",
                      self.check("spec", code=1))

    def test_after_cites_its_domain_or_one_it_depends_on(self):
        self.domain("tasks")
        self.write("docs/tasks/model.md", "# Tasks: model\n\n## Tasks\n\nState:\n- `tasks: set of /tasks/model/task`\n\n"
                   "## Task\n\nEntity:\n- `title: string`\n")
        self.write("docs/tasks/migrations.md", "# Tasks: migrations\n\n## Titles\n\n"
                   "After:\n- /users/migrations/name-trim\n\nEarlier:\n- titles may be blank.\n\n"
                   "Cases:\n- [!t] Effect: each blank title becomes `Task`.\n")
        self.assertIn("/users/migrations/name-trim: /tasks does not declare /users", self.check("spec", code=1))


class Citations(Project):
    """Where a test file cites a path: in its comments."""

    def test_a_string_of_python_cites_nothing(self):
        self.write("tests/test_add.py", TEST + 'a = "# /operations/gone"\nb = """\n# /operations/gone\n"""\n')
        self.assertIn("All checks pass.", self.check("tests"))
        self.write("tests/test_add.py", 'a = "# /operations/add/adds"\n')
        self.assertIn("[coverage]", self.check("tests", code=1))
        self.write("docs/operations.md", OPERATIONS.replace("a new task", "a new task, first"))
        self.assertEqual("", self.check("impacted"))

    def test_a_comment_after_a_string_of_python(self):
        self.write("tests/test_add.py", TEST + 'a = "#"  # /operations/gone\n')
        self.assertIn("tests/test_add.py:3: /operations/gone does not resolve", self.check("tests", code=1))

    def test_a_file_that_python_cannot_read_is_read_as_any_other(self):
        self.write("tests/test_add.py", TEST + 'a = """\n# /operations/gone\n')
        self.assertIn("tests/test_add.py:4: /operations/gone does not resolve", self.check("tests", code=1))


class Impacted(Project):

    def test_tests_citing_a_new_or_changed_path(self):
        remove = "\n## Remove\n\nCases:\n- [removes] Effect: no task.\n"
        self.write("docs/operations.md", OPERATIONS + remove)
        self.write("tests/test_remove.py", "# /operations/remove/removes\n")
        self.write("tests/test_section.py", "# /operations/add\n")
        self.commit()
        self.assertEqual("", self.check("impacted"))
        self.write("docs/operations.md", OPERATIONS.replace("a new task", "a new task, first") + remove)
        self.assertEqual("tests/test_add.py\ntests/test_section.py\n", self.check("impacted"))
        self.write("docs/operations.md", OPERATIONS + "- [twice] Effect: two tasks.\n" + remove)
        self.write("tests/test_twice.py", "# /operations/add/twice\n")
        self.assertEqual("tests/test_section.py\ntests/test_twice.py\n", self.check("impacted"))

    def test_a_nested_line_changes_its_tag(self):
        self.write("docs/operations.md", OPERATIONS.replace("- [adds] Effect: a new task.",
                                                            "1. [adds] Otherwise:\n   - Effect: a new task."))
        self.commit()
        self.write("docs/operations.md", OPERATIONS.replace("- [adds] Effect: a new task.",
                                                            "1. [adds] Otherwise:\n   - Effect: two tasks."))
        self.assertEqual("tests/test_add.py\n", self.check("impacted"))

    def test_a_statement_using_a_changed_definition(self):
        model = ("# App: model\n\n## Task\n\nDefinitions:\n"
                 "- [late] `late(task: /model/task): boolean`: its date is past.\n")
        self.write("docs/model.md", model)
        self.write("docs/operations.md", OPERATIONS + "- [late] When `late(task)`: refused.\n")
        self.write("tests/test_late.py", "# /operations/add/late\n")
        self.write("tests/test_def.py", "# /model/task/late\n")
        self.commit()
        self.write("docs/model.md", model.replace("its date is past", "its date is past by a day"))
        self.assertEqual("tests/test_def.py\ntests/test_late.py\n", self.check("impacted"))

    def test_a_statement_citing_a_changed_tag(self):
        self.write("docs/ui.md", "# App: ui\n\nRules:\n- [!lang] Each page is in English.\n")
        self.write("docs/security.md", "# App: security\n\nAssets:\n- Tasks: the tasks.\n\n## Page\n\n"
                   "Exposes:\n- The tasks.\n\nThreats:\n- [t] A threat.\n"
                   "  - Mitigated: in English.\n    - /ui/general/lang\n")
        self.write("tests/test_threat.py", "# /security/page/t\n")
        self.commit()
        self.write("docs/ui.md", "# App: ui\n\nRules:\n- [!lang] Each page is in French.\n")
        self.assertEqual("tests/test_threat.py\n", self.check("impacted"))

    def test_an_event_changes_with_its_clauses(self):
        self.write("docs/ui.md", UI)
        self.write("tests/test_ui.py", "# /ui/dialog-rename/cancel-click\n")
        self.commit()
        self.write("docs/ui.md", UI.replace("- click on ./cancel\n", "- escape on ./cancel\n"))
        self.assertEqual("tests/test_ui.py\n", self.check("impacted"))

    def test_since_a_given_base(self):
        base = self.git("rev-parse", "HEAD").strip()
        self.write("docs/operations.md", OPERATIONS.replace("a new task", "a new task, first"))
        self.commit()
        self.assertEqual("", self.check("impacted"))
        self.assertEqual("tests/test_add.py\n", self.check("impacted", "--base", base))


class Recite(Project):
    """The citations of the tests follow the paths.txt of a feature."""
    NEW = OPERATIONS.replace("## Add", "## Create").replace("[adds]", "[creates]")
    TABLE = "# moved\n/operations/add/* -> /operations/create/*\n/operations/add/adds -> /operations/create/creates\n"

    def setUp(self):
        super().setUp()
        self.write("docs_future/remove/BACKLOG.md", BACKLOG)
        self.write("docs_future/remove/paths.txt", self.TABLE)
        self.commit()
        self.check("open", "remove", "1")
        self.write("docs/operations.md", self.NEW)
        self.check("save")

    def land(self):
        self.check("integrate", "remove")

    def table(self, text):
        self.write("docs_future/remove/paths.txt", text)

    def test_a_complete_table_passes_before_the_landing_and_writes_nothing(self):
        self.assertIn("All checks pass.", self.check("recite", "remove"))
        self.assertEqual(TEST, self.read("tests/test_add.py"))

    def test_a_path_that_moves_without_a_line_is_reported(self):
        self.table("")
        self.assertIn("tests/test_add.py:1: /operations/add/adds moves, and has no line in paths.txt",
                      self.check("recite", "remove", code=1))

    def test_a_new_path_that_does_not_resolve_is_reported(self):
        self.table("/operations/add/adds -> /operations/create/nothing\n")
        self.assertIn("paths.txt:1: /operations/create/nothing does not resolve",
                      self.check("recite", "remove", code=1))
        self.table("/operations/add/* -> /operations/create/*\n")
        self.assertIn("/operations/add/adds becomes /operations/create/adds, which does not resolve",
                      self.check("recite", "remove", code=1))

    def test_a_malformed_line_is_reported(self):
        self.table("/operations/add/adds /operations/create/creates\n")
        self.assertIn("paths.txt:1: a line is", self.check("recite", "remove", code=1))
        self.table("/operations/add/* -> /operations/create\n")
        self.assertIn("stands at the end of both paths", self.check("recite", "remove", code=1))
        self.table(self.TABLE + "/operations/add/adds -> none\n")
        self.assertIn("has two lines", self.check("recite", "remove", code=1))

    def test_write_waits_for_the_patches(self):
        self.assertIn("still has patches", self.check("recite", "remove", "--write", code=1))
        self.assertEqual(TEST, self.read("tests/test_add.py"))

    def test_write_rewrites_the_comments_alone_and_keeps_the_rest(self):
        self.land()
        (self.root / "tests/test_add.py").unlink()
        self.write("tests/test_add.js", 'a = "/operations/add/adds"  // /operations/add/adds, "/operations/add/adds"\r\n'
                   "/* /operations/add/adds */ b = '/operations/add/adds'\n// /other/path")
        self.check("recite", "remove", "--write")
        with open(self.root / "tests/test_add.js", newline="") as f:
            self.assertEqual('a = "/operations/add/adds"  // /operations/create/creates, "/operations/add/adds"\r\n'
                             "/* /operations/create/creates */ b = '/operations/add/adds'\n// /other/path", f.read())
        self.assertIn("All checks pass.", self.check("tests"))

    def test_write_leaves_the_strings_of_python(self):
        self.land()
        self.write("tests/test_add.py", 'é = "# /operations/add/adds"  # é /operations/add/adds\r\n'
                   'b = """\n# /operations/add/adds\n"""\n# /other/path')
        self.check("recite", "remove", "--write")
        with open(self.root / "tests/test_add.py", newline="") as f:
            self.assertEqual('é = "# /operations/add/adds"  # é /operations/create/creates\r\n'
                             'b = """\n# /operations/add/adds\n"""\n# /other/path', f.read())

    def test_write_moves_every_path_below(self):
        self.write("docs/operations.md", self.NEW.replace("creates", "adds"))
        self.git("rm", "-q", "--cached", "docs_future/remove/BACKLOG.md")
        (self.root / "docs_future/remove/1.patch").unlink()
        self.table("/operations/add/* -> /operations/create/*\n")
        self.check("recite", "remove", "--write")
        self.assertIn("# /operations/create/adds", self.read("tests/test_add.py"))

    def test_two_paths_that_trade_places(self):
        self.write("docs/operations.md", OPERATIONS + "- [other] Effect: nothing.\n")
        (self.root / "docs_future/remove/1.patch").unlink()
        self.table("/operations/add/adds -> /operations/add/other\n/operations/add/other -> /operations/add/adds\n")
        self.write("tests/test_add.py", "# /operations/add/adds\n# /operations/add/other\n")
        self.check("recite", "remove", "--write")
        self.assertEqual("# /operations/add/other\n# /operations/add/adds\n", self.read("tests/test_add.py"))

    def test_a_citation_repeated_by_the_rewriting_is_dropped(self):
        self.land()
        self.table(self.TABLE + "/operations/add/old -> /operations/create/creates\n")
        self.write("tests/test_add.py", "    # /operations/add/adds\n    # /operations/add/old\n    def test(): pass\n"
                   "    # /operations/add/old\n    def test_2(): pass\n")
        self.check("recite", "remove", "--write")
        self.assertEqual("    # /operations/create/creates\n    def test(): pass\n"
                         "    # /operations/create/creates\n    def test_2(): pass\n", self.read("tests/test_add.py"))

    def test_a_path_with_several_or_no_new_path_is_left_by_hand(self):
        self.land()
        for new, message in (("/operations/create/creates, /operations/create",
                              "choose by hand, among /operations/create/creates, /operations/create"),
                             ("none", "choose by hand, its statement is gone")):
            self.table(f"/operations/add/adds -> {new}\n")
            self.assertIn(f"tests/test_add.py:1: /operations/add/adds: {message}",
                          self.check("recite", "remove", "--write", code=1))
            self.assertEqual(TEST, self.read("tests/test_add.py"))

    def test_a_wrong_table_writes_nothing(self):
        self.land()
        self.table(self.TABLE + "/operations/add/old -> /operations/nothing\n")
        self.check("recite", "remove", "--write", code=1)
        self.assertEqual(TEST, self.read("tests/test_add.py"))

    def changes(self, path, title="Changes of behavior"):
        self.write("docs_future/remove/BACKLOG.md", BACKLOG + f"\n## {title}\n\n- {path}: today, one; it will be two.\n")
        self.commit()

    def test_a_change_of_behavior_names_the_path_it_replaces(self):
        gone = "/operations/add/adds does not resolve"
        self.changes("/operations/add/adds")
        self.assertNotIn(gone, self.check("spec", code=None))
        self.check("open", "remove", "1")
        self.assertNotIn(gone, self.check("spec", code=None))
        self.check("save")
        self.land()
        self.assertNotIn(gone, self.check("spec", code=None))
        self.commit()
        self.assertIn(gone, self.check("spec", code=1))
        self.assertNotIn(gone, self.check("spec", "--base", "HEAD~1", code=None))

    def test_a_replaced_path_resolves_only_under_the_changes_of_behavior(self):
        self.changes("/operations/add/adds", "Lessons")
        self.check("open", "remove", "1")
        self.assertIn("/operations/add/adds does not resolve", self.check("spec", code=1))

    def test_a_change_of_behavior_with_an_unknown_path_is_reported(self):
        self.changes("/operations/add/nothing")
        self.check("open", "remove", "1")
        self.assertIn("/operations/add/nothing does not resolve", self.check("spec", code=1))

    def test_the_landing_is_an_increment_of_the_outline_without_a_patch(self):
        self.write("docs_future/remove/BACKLOG.md", BACKLOG + "2. Landing: `migrate`, the patches land.\n")
        self.assertNotIn("[outline]", self.check("spec", code=None))


if __name__ == "__main__":
    unittest.main()
