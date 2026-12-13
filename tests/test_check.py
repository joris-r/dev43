"""Tests of scripts/check.py: the default layout, and the folders
declared by .dev43.toml. Run: python3 -m unittest discover tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parent.parent / "scripts" / "check.py"

OPERATIONS = """# Operations

## Add

Cases:
- [adds] Effect: a new task.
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

    def test_a_quoted_path_is_no_citation(self):
        self.write("tests/test_add.py", TEST + 'ROUTE = "/operations/signin"\n')
        self.assertIn("All checks pass.", self.check("tests"))
        self.write("tests/test_add.py", TEST + "# /operations/signin\n")
        self.assertIn("/operations/signin does not resolve", self.check("tests", code=1))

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
        self.write(f"{self.docs}/overview.md", "# Overview\n\nSee docs_future/BACKLOG.md.\n")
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


TASKS_MODEL = """# Model

## Tasks

- `tasks: set of /tasks/model/task`

## Task

Something to do.

Entity:
- `title: /tasks/model/title`
- `owner: /users/model/user`

Invariants:
- [owned] A task is **open** or done.

Definitions:
- [open] A task is **open** when not done.

## Title

- A `string`.

Invariants:
- [form] 1 to 80 characters.
"""
USERS_MODEL = """# Model

## Users

- `users: set of /users/model/user`

## User

Entity:
- `name: string`
"""


class Model(Project):
    """model.md, the definitions, the dependencies and the groups."""

    def setUp(self):
        super().setUp()
        self.write("docs/tasks/README.md", "# Tasks\n\nDepends on: /users.\n")
        self.write("docs/tasks/model.md", TASKS_MODEL)
        self.write("docs/users/README.md", "# Users\n\nDepends on: none.\n")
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
        self.write("docs/tasks/README.md", "# Tasks\n\nDepends on: none.\n")
        self.assertIn("/tasks does not declare /users", self.check("spec", code=1))

    def test_a_type_is_a_section_of_a_model(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace("/tasks/model/title", "/tasks/operations/add"))
        self.assertIn("is no section of a model.md", out)

    def test_a_tag_is_in_a_list_of_invariants_or_definitions(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL.replace(
            "- `title: /tasks/model/title`", "- [title] `title: /tasks/model/title`"))
        self.assertIn("tag [title] outside the Invariants: and Definitions: lists", out)

    def test_the_labels_keep_their_order(self):
        out = self.findings("docs/tasks/model.md", TASKS_MODEL + "\nInvariants:\n- [more] More.\n")
        self.assertIn("Invariants: out of place in Title", out)

    def test_the_state_is_named_after_the_domain(self):
        out = self.findings("docs/users/model.md", USERS_MODEL.replace("## Users", "## People"))
        self.assertIn("named after the domain /users", out)

    def test_the_top_level_state_is_named_state(self):
        model = USERS_MODEL.replace("/users/model", "/model")
        out = self.findings("docs/model.md", model.replace("## Users", "## Installation"))
        self.assertIn("named State at the top level", out)
        self.write("docs/model.md", model.replace("## Users", "## State"))
        self.assertIn("All checks pass.", self.check("spec"))

    def test_an_entity_is_held_in_the_state(self):
        out = self.findings("docs/users/model.md", USERS_MODEL.replace(
            "- `users: set of /users/model/user`", "- `count: integer`"))
        self.assertIn("entity /users/model/user is held in no field of the state", out)

    def test_a_bold_name_is_a_definition_in_reach(self):
        out = self.findings("docs/users/model.md", USERS_MODEL + "\nInvariants:\n- [named] Every user is **open**.\n")
        self.assertIn("**open** names no definition of /users", out)

    def test_a_plural_names_its_definition(self):
        self.write("docs/tasks/model.md", TASKS_MODEL + "- [some] Some tasks are **opens**.\n")
        self.write("docs/security.md", "# Security\n\n## Threats\n\n- [x] Reads the **open** tasks.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_no_domain_depends_on_the_top_level(self):
        self.write("docs/model.md", "# Model\n\n## Shared\n\n- A `string`.\n")
        out = self.findings("docs/users/model.md", USERS_MODEL + "- `nick: /model/shared`\n")
        self.assertIn("/model/shared: no domain depends on the top level", out)

    def test_the_top_level_depends_on_every_domain(self):
        self.write("docs/scenarios.md", "# Scenarios\n\n## One\n\nAbout /users/model/user.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_group_is_in_the_path(self):
        self.write("docs/security.md", "# Security\n\n## Threats\n\n### The page\n\n- [read] Reads.\n")
        self.write("docs/scenarios.md", "# Scenarios\n\n## One\n\nPlays /security/threats/the-page/read.\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/scenarios.md", "# Scenarios\n\n## One\n\nPlays /security/threats/read.\n")
        self.assertIn("/security/threats/read does not resolve", self.check("spec", code=1))


ACCOUNTS_OPS = """# Operations

## Signed-in request

Inputs:
- `session: optional string`

Cases:
1. [unauthenticated] When `session` is no session.
2. [signed-in] Otherwise:
   - Effect: free.
   - Result: free.

## Delete account

Extends /accounts/operations/signed-in-request.

Inputs:
- `session: optional string`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [deleted] Otherwise:
   - Effect: the user is deleted.
"""
BOARDS_OPS = """# Operations

## Item request

Extends /accounts/operations/signed-in-request.

Inputs:
- `session: optional string`
- `id: string`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] When no item has `id`.
3. [owner]
   - When any of:
     - the item is not the user's;
     - the item is archived.
4. [other] Otherwise:
   - Effect: free.
   - Result: free.

## Rename

Extends /boards/operations/item-request.

Inputs:
- `session: optional string`
- `id: string`
- `title: string`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] /boards/operations/item-request/unknown applies.
3. [owner] /boards/operations/item-request/owner applies.
4. [renamed] Otherwise:
   - Effect: the item has `title`.
   - Result: `title: string`, `title`.

## Delete account

Extends /accounts/operations/delete-account.

Inputs:
- `session: optional string`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [deleted] /accounts/operations/delete-account/deleted applies, and:
   - Effect: the user's items are deleted.

## Count

Cases:
- [count] Result: `count: integer`, the number of items.
"""


class Operations(Project):
    """The cases of operations.md, the extensions and [reach]."""

    def setUp(self):
        super().setUp()
        self.write("docs/accounts/README.md", "# Accounts\n\nDepends on: none.\n")
        self.write("docs/accounts/operations.md", ACCOUNTS_OPS)
        self.write("docs/boards/README.md", "# Boards\n\nDepends on: /accounts.\n")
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

    def test_the_last_numbered_case_is_otherwise(self):
        self.assertIn("/boards/operations/rename/renamed: the last case is Otherwise",
                      self.boards("4. [renamed] Otherwise:", "4. [renamed] When `title` is new:"))

    def test_a_single_case_is_unnumbered_without_a_guard(self):
        self.assertIn("a single case is unnumbered, without a guard",
                      self.boards("- [count] Result:", "- [count] When there are items. Result:"))
        self.assertIn("several cases are numbered",
                      self.boards("- [count] Result: `count: integer`, the number of items.\n",
                                  "- [count] When there are items.\n- [none] Otherwise.\n"))

    def test_a_guard_ends_with_a_colon_when_items_follow(self):
        self.assertIn("/boards/operations/item-request/unknown: the guard ends with '.'",
                      self.boards("When no item has `id`.", "When no item has `id`:"))
        self.assertIn("/boards/operations/rename/renamed: the guard ends with ':'",
                      self.boards("4. [renamed] Otherwise:", "4. [renamed] Otherwise."))

    def test_a_compound_guard_is_the_first_item(self):
        self.assertIn("/boards/operations/item-request/owner: its first item is - When all of:",
                      self.boards("   - When any of:", "   - When some of:"))

    def test_an_extension_lists_every_inherited_case_in_order(self):
        self.assertIn("/boards/operations/rename does not list /boards/operations/item-request/owner, in order",
                      self.boards("3. [owner] /boards/operations/item-request/owner applies.\n", ""))
        out = self.boards("2. [unknown] /boards/operations/item-request/unknown applies.\n"
                          "3. [owner] /boards/operations/item-request/owner applies.\n",
                          "2. [owner] /boards/operations/item-request/owner applies.\n"
                          "3. [unknown] /boards/operations/item-request/unknown applies.\n")
        self.assertIn("does not list /boards/operations/item-request/unknown, in order", out)

    def test_a_free_case_is_replaced_but_others_are_listed(self):
        out = self.boards("1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.\n"
                          "2. [unknown] When", "1. [unknown] When")
        self.assertIn("/boards/operations/item-request does not list "
                      "/accounts/operations/signed-in-request/unauthenticated", out)
        self.assertNotIn("signed-in-request/signed-in", out)

    def test_a_listed_case_keeps_its_tag(self):
        self.assertIn("/boards/operations/item-request/owner keeps its tag [owner]",
                      self.boards("3. [owner] /boards/", "3. [mine] /boards/"))

    def test_a_new_case_has_a_new_tag(self):
        self.assertIn("a new case has a new tag, not [other]",
                      self.boards("4. [renamed] Otherwise:", "4. [other] Otherwise:"))

    def test_an_extension_names_every_inherited_input(self):
        self.assertIn("/boards/operations/rename does not name the inherited input id",
                      self.boards("- `id: string`\n- `title: string`", "- `title: string`"))

    def test_applies_and_only_in_another_domain(self):
        out = self.boards("3. [owner] /boards/operations/item-request/owner applies.",
                          "3. [owner] /boards/operations/item-request/owner applies, and:\n"
                          "   - Effect: the item is touched.")
        self.assertIn("/boards/operations/rename: applies, and: changes only another domain", out)

    def test_an_extension_in_its_own_domain_passes(self):
        self.write("docs/operations.md", OPERATIONS + "\n## Add again\n\nExtends /operations/add.\n\n"
                   "Cases:\n1. [adds] /operations/add/adds applies.\n")
        self.assertIn("All checks pass.", self.check("spec"))

    def test_a_same_name_extension_is_in_a_dependent_domain(self):
        self.write("docs/boards/README.md", "# Boards\n\nDepends on: none.\n")
        out = self.check("spec", code=1)
        self.assertIn("Extends /accounts/operations/delete-account: not an operation of its domain "
                      "or of a declared one", out)

    def test_a_same_name_extension_adds_no_case(self):
        self.assertIn("/boards/operations/delete-account: a same-name extension adds no case",
                      self.boards("   - Effect: the user's items are deleted.\n",
                                  "   - Effect: the user's items are deleted.\n3. [kept] Otherwise.\n"))

    def test_a_same_name_extension_adds_no_input(self):
        out = self.boards("- `session: optional string`\n\nCases:\n1. [unauthenticated] /accounts/operations/"
                          "signed-in-request/unauthenticated applies.\n2. [deleted]",
                          "- `session: optional string`\n- `force: boolean`\n\nCases:\n1. [unauthenticated] "
                          "/accounts/operations/signed-in-request/unauthenticated applies.\n2. [deleted]")
        self.assertIn("a same-name extension adds no input, not force", out)

    def test_a_same_name_extension_adds_no_result(self):
        self.assertIn("/boards/operations/delete-account: a same-name extension adds no result",
                      self.boards("   - Effect: the user's items are deleted.\n",
                                  "   - Effect: the user's items are deleted.\n"
                                  "   - Result: `count: integer`, the items deleted.\n"))

    def test_reach_is_a_notice(self):
        self.write("docs/ui.md", "# UI\n\n## Page\n\n- [rename] Runs /boards/operations/rename.\n"
                   "- [add] Runs /operations/add.\n")
        out = self.check("spec")
        self.assertIn("Notice [reach]", out)
        self.assertIn("/boards/operations/count is run by no ui.md or api.md", out)
        for reached in ("rename", "item-request", "delete-account"):
            self.assertNotIn(f"/boards/operations/{reached} is run by", out)
        self.assertNotIn("/accounts/operations/delete-account is run by", out)
        self.assertIn("All checks pass.", out)

    def test_an_effect_line_runs_an_operation(self):
        self.write("docs/ui.md", "# UI\n\n## Page\n\n- [rename] Runs /boards/operations/rename.\n"
                   "- [add] Runs /operations/add.\n")
        self.boards("   - Effect: the item has `title`.",
                    "   - Effect: runs /boards/operations/count.", code=0)
        self.assertNotIn("Notice", self.check("spec"))

    def test_a_mark_does_not_break_a_case(self):
        self.boards("3. [owner]\n   - When any of:", "3. [owner]\n   <!-- @dev43:unsure -->\n   - When any of:", code=0)
        self.boards("When no item has `id`.", "When no item has `id`. <!-- @dev43:unsure -->", code=0)

    def test_a_run_is_an_item_of_effect(self):
        self.write("docs/ui.md", "# UI\n\n## Page\n\n- [rename] Runs /boards/operations/rename.\n"
                   "- [add] Runs /operations/add.\n")
        self.boards("   - Effect: the item has `title`.",
                    "   - Effect:\n     - the item has `title`;\n     - runs /boards/operations/count.", code=0)
        self.assertNotIn("Notice", self.check("spec"))


if __name__ == "__main__":
    unittest.main()
