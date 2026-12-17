"""Tests of scripts/check.py: the default layout, and the folders
declared by .dev43.toml. Run: python3 -m unittest discover tests"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parent.parent / "scripts" / "check.py"

OPERATIONS = """# Todo: operations

## Add

Trigger:
- Each morning.

Cases:
- [adds] Always: adds a task.
"""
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
        self.write("tests/test_add.py", TEST)
        self.write(f"{self.future}/BACKLOG.md", "# Backlog\n")
        self.commit()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.top, check=True,
                              capture_output=True, text=True).stdout

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "state")

    def check(self, *args, cwd="", code=0):
        out = subprocess.run([sys.executable, str(CHECK), *args], cwd=self.root / cwd,
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, code, out.stdout + out.stderr)
        return out.stdout + out.stderr


class DefaultLayout(Project):

    def test_spec_and_tests_pass(self):
        self.assertIn("All checks pass.", self.check("spec"))
        self.assertIn("All checks pass.", self.check("tests"))

    def test_an_uncited_tag_is_reported(self):
        self.write("tests/test_add.py", "def test_add():\n    pass\n")
        out = self.check("tests", code=1)
        self.assertIn("/operations/add/adds has no test", out)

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
        self.write(f"{self.docs}/testing.md", "# Todo: testing\n\nStatements:\n- /operations/nothing\n")
        self.write(f"{self.future}/test-notes/BACKLOG.md", "# Notes\n\n/operations/nothing\n")
        out = self.check("tests")
        self.assertNotIn("/operations/nothing", out)

    def test_docs_citing_the_future_folder(self):
        self.write(f"{self.docs}/overview.md", "# Todo: overview\n\nPurpose:\n- See docs_future/BACKLOG.md.\n")
        self.assertIn("cites TECH_DOC/DEV43/docs_future/", self.check("spec", code=1))

    def test_open_save_round_trip(self):
        feature = f"{self.future}/remove"
        self.write(f"{feature}/BACKLOG.md", BACKLOG)
        self.commit()
        before = self.read(f"{self.docs}/operations.md")
        self.assertIn("Opened", self.check("open", "remove", "1"))
        self.assertIn("is open", self.check("spec", code=1))
        self.write(f"{self.docs}/operations.md", before + "\n## Remove\n\nCases:\n- [removes] Always: removes a task.\n")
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


class NestedInSubfolder(Nested):
    """The project in a subfolder of the git repository."""
    project = "app"

    def test_open_save_from_the_git_root(self):
        self.write(f"{self.future}/remove/BACKLOG.md", BACKLOG)
        self.commit()
        self.check("open", "remove", "1", cwd="tests")
        self.write(f"{self.docs}/operations.md", OPERATIONS + "\n## Remove\n\nCases:\n- [removes] Always: removes.\n")
        self.check("save", cwd="tests")
        patch = self.read(f"{self.future}/remove/1.patch")
        self.assertIn(f"+++ b/{self.docs}/operations.md", patch)


class DefaultInSubfolder(Project):
    project = "app"

    def test_round_trip(self):
        self.write(f"{self.future}/remove/BACKLOG.md", BACKLOG)
        self.commit()
        self.check("open", "remove", "1")
        self.write(f"{self.docs}/operations.md", OPERATIONS + "\n## Remove\n\nCases:\n- [removes] Always: removes.\n")
        self.check("save")
        self.assertIn("+++ b/docs/operations.md", self.read(f"{self.future}/remove/1.patch"))
        self.assertEqual(self.read(f"{self.docs}/operations.md"), OPERATIONS)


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


class Form(Project):
    """[form], and the paths and lists of the normalised documents."""

    def spec(self, rel, text, code=1):
        self.write(f"{self.docs}/{rel}", text)
        return self.check("spec", code=code)

    def test_the_title_follows_the_path(self):
        self.assertIn("the title is not `# <software>: overview`",
                      self.spec("overview.md", "# Overview\n\nPurpose:\n- A list.\n"))
        self.assertIn("the title is not `# Users: index`",
                      self.spec("users/README.md", "# Accounts: index\n"))
        self.write(f"{self.docs}/overview.md", "# Todo: overview\n")
        self.spec("users/README.md", "# Users: index\n", code=0)
        self.spec("ui.md", "# Todo: UI\n", code=0)

    def test_a_section_holds_only_clauses(self):
        out = self.spec("overview.md", "# Todo: overview\n\nA list of tasks.\n\n- Loose.\n")
        self.assertIn("a line outside a list is a clause word", out)
        self.assertIn("a list outside a clause", out)
        out = self.spec("overview.md", "# Todo: overview\n\nPurpose:\n\n### More\n")
        self.assertIn("Purpose: has no list", out)
        self.assertIn("a ### heading", out)

    def test_the_clause_words_of_a_document(self):
        out = self.spec("overview.md", "# Todo: overview\n\nNon-goals:\n- Sync.\n\n"
                        "Purpose:\n- A list.\n\nGoal:\n- None.\n\nPurpose:\n- Again.\n")
        self.assertIn("Purpose: comes before Non-goals:", out)
        self.assertIn("Goal: is no clause of the anonymous section of overview", out)
        self.assertIn("Purpose: twice in this section", out)
        self.spec("overview.md", "# Todo: overview\n\nPurpose:\n- A list.\n\n"
                  "Statements:\n- Any.\n\nNon-goals:\n- Sync.\n", code=0)

    def test_a_mark_and_an_item_with_code(self):
        self.spec("contents.md", "# Todo: contents\n\n## Empty\n\n<!-- @dev43:unsure -->\n"
                  "Goal:\n- Invite.\n\nExample:\n- English:\n  ```\n  No task.\n  ```\n", code=0)

    def test_every_operation_has_cases(self):
        out = self.spec("operations.md", OPERATIONS + "\n## Remove\n\nInputs:\n- `n: integer`\n")
        self.assertIn("operation Remove has no Cases:", out)

    def test_values_alone(self):
        out = self.spec("model.md", "# Todo: model\n\n## Course\n\nMeaning:\n- A course.\n\n"
                        "Fields:\n- `n: integer`\n\nValues:\n- `main`\n")
        self.assertIn("Course: Values: comes alone after Meaning:", out)

    def test_a_design_section_names_an_element(self):
        self.write(f"{self.docs}/ui.md", "# Todo: UI\n\n## Card\n\nShows:\n- [title] Its title.\n\n"
                   "Actions:\n- [add] Runs /operations/add.\n")
        out = self.spec("design.md", "# Todo: design\n\n## Card\n\nStatements:\n- Grey.\n\n"
                        "## Board\n\nStatements:\n- White.\n")
        self.assertIn("design section Board names no element", out)
        self.assertNotIn("design section Card", out)

    def test_an_anonymous_tag_has_the_general_segment(self):
        self.write(f"{self.docs}/ui.md", "# Todo: UI\n\n## Page\n\nActions:\n"
                   "- [add] Runs /operations/general/add.\n")
        self.spec("operations.md", OPERATIONS.replace(
            "## Add", "All operations:\n- [add] Refused when full.\n\n## Add"), code=0)

    def test_no_section_is_named_general(self):
        out = self.spec("operations.md", OPERATIONS + "\n## General\n\nCases:\n- [ok] Always: ok.\n")
        self.assertIn("section General takes the path /operations/general", out)

    def test_a_file_of_a_folder_of_one_kind_is_a_section(self):
        self.write(f"{self.docs}/ui.md", "# Todo: UI\n\n## Page\n\nActions:\n"
                   "- [pay] Runs /scenarios/checkout, /scenarios/general/paid.\n")
        self.write(f"{self.docs}/_scenarios/general.md", "# Todo: general\n\nStatements:\n"
                   "- [paid] Every scenario ends paid.\n")
        scenario = "Start:\n- A cart.\n\nSteps:\n1. Pays.\n"
        self.spec("_scenarios/checkout.md", f"# Todo: Checkout\n\n{scenario}", code=0)
        out = self.spec("scenarios.md", f"# Todo: scenarios\n\n## Checkout\n\n{scenario}")
        self.assertIn("/scenarios/checkout is already defined at docs/_scenarios/checkout.md:1", out)
        out = self.spec("_scenarios/checkout.md", f"# Todo: Checkout\n\n## Refund\n\n{scenario}")
        self.assertIn("a ## heading; a file of a folder of one kind is one section", out)

    def test_a_kind_is_in_one_form(self):
        out = self.spec("_operations/remove.md",
                        "# Todo: Remove\n\nTrigger:\n- At night.\n\nCases:\n- [removes] Always: removes.\n")
        self.assertIn("operations.md and _operations/ both hold the kind", out)

    def test_a_file_of_operations_lists_as_its_operation(self):
        (self.root / self.docs / "operations.md").unlink()
        self.write(f"{self.docs}/_operations/add.md",
                   "# Todo: Add\n\nTrigger:\n- Each evening.\n\nCases:\n- [adds] Always: adds a task.\n")
        self.write(f"{self.docs}/_operations/general.md",
                   "# Todo: general\n\nAll operations:\n- [full] Refused when full.\n")
        out = self.check("spec")
        self.assertIn("  /operations/add: dependents every domain", out)
        self.assertIn("  /operations/general: dependents every domain", out)

    def test_a_mockup_exists(self):
        ui = "# Todo: UI\n\n## Card\n\nMockup:\n- `_design/card.html`\n\nShows:\n- [title] Its title.\n"
        self.assertIn("mockup _design/card.html does not exist", self.spec("ui.md", ui))
        self.write(f"{self.docs}/_design/card.html", "<p>card</p>")
        self.spec("ui.md", ui, code=0)

    def test_depends_extends_and_trigger_are_lists(self):
        self.write(f"{self.docs}/users/README.md", "# Users: index\n")
        self.write(f"{self.docs}/users/operations.md",
                   "# Users: operations\n\n## Join\n\nTrigger:\n- At sign-up.\n\n"
                   "Cases:\n- [joined] Always: joins.\n")
        self.write(f"{self.docs}/ui.md", "# Todo: UI\n\n## Page\n\nActions:\n"
                   "- [add] Runs /operations/add.\n")
        out = self.spec("tasks/operations.md",
                        "# Tasks: operations\n\n## Join\n\nExtends:\n- /users/operations/join\n\n"
                        "Cases:\n- [listed] Always: lists.\n")
        self.assertIn("/users/operations/join: /tasks does not declare /users", out)
        self.write(f"{self.docs}/tasks/README.md",
                   "# Tasks: index\n\nDepends on:\n- [/users](../users/README.md): the accounts.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_the_anonymous_section_is_listed_when_changed(self):
        out = self.spec("operations.md", "# Todo: operations\n\nAll operations:\n"
                        "- [full] Refused when full.\n\n" + OPERATIONS.split("\n", 2)[2], code=0)
        self.assertIn("  /operations/general: dependents every domain", out)


class ReferenceSpecifications(unittest.TestCase):
    """The specifications of skills/specification/ pass the checks."""

    def test_cli_and_web(self):
        skills = CHECK.parent.parent / "skills" / "specification"
        for name in ("cli", "web"):
            text = (skills / f"{name}.md").read_text(encoding="utf-8")
            with tempfile.TemporaryDirectory(prefix="dev43-ref-") as tmp:
                docs = Path(tmp) / "docs"
                for rel, body in re.findall(r"## `([^`]+)`\n\n````markdown\n(.*?)````", text, re.S):
                    (docs / rel).parent.mkdir(parents=True, exist_ok=True)
                    (docs / rel).write_text(body, encoding="utf-8")
                for rel in re.findall(r"`(_design/[^`]+)`", text):
                    (docs / rel).parent.mkdir(parents=True, exist_ok=True)
                    (docs / rel).write_text("mockup", encoding="utf-8")
                subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
                out = subprocess.run([sys.executable, str(CHECK), "spec"], cwd=tmp,
                                     capture_output=True, text=True)
                self.assertEqual(out.returncode, 0, f"{name}.md: {out.stdout}{out.stderr}")


if __name__ == "__main__":
    unittest.main()
