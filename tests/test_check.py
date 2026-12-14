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


REACH_API = """# API

## General

- [unauthenticated] 401.

## Rename

`PATCH /items/<id>` runs /boards/operations/rename.

- [unknown] 404.
- [owner] 403.
- [renamed] 200.

## Add

`POST /tasks` runs /operations/add.

- [adds] 201.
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
        self.write("docs/api.md", REACH_API)
        out = self.check("spec")
        self.assertIn("Notice [reach]", out)
        self.assertIn("/boards/operations/count is run by no ui.md or api.md", out)
        for reached in ("rename", "item-request", "delete-account"):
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


IF_ACCOUNTS = """# Operations

## Signed-in request

Inputs:
- `visitor: string`

Cases:
1. [unauthenticated] When `visitor` is signed out.
2. [signed-in] Otherwise:
   - Effect: free.
   - Result: free.

## Clean up

Cases:
- [cleaned] Effect: the expired sessions are deleted.
"""
IF_BOARDS = """# Operations

## Show board

Extends /accounts/operations/signed-in-request.

Inputs:
- `visitor: string`
- `id: string`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] When no board has `id`.
3. [shown] Otherwise:
   - Result: `board: string`, the board.

## Rename

Extends /accounts/operations/signed-in-request.

Inputs:
- `visitor: string`
- `id: string`
- `title: string`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] When no item has `id`.
3. [owner] When the item is not the user's.
4. [renamed] Otherwise:
   - Effect: the item has `title`.
"""
UI_GENERAL = """## General

- `visitor`: the visitor of this browser.
- [unauthenticated] Goes to the page Sign in.
"""
UI_BOARD = """## Page Board

At `/boards/<id>`.

1. [title] The board's title of the last ./data:shown; empty before
   it.
2. [items] Its items, in order.
   1. [item] An item: its title.
      1. [rename] Button "Rename".
3. [dialog] Dialog Rename, closed.

Events:
- [arrive] Runs /boards/operations/show-board.
- [data:unknown] ./title shows "This board no longer exists."
- [data:shown] ./title and ./items show its result.
- [data:no-answer] ./title shows "The board cannot be shown now."
- [rename:click] Opens ./dialog with the item.
- [dialog:close] Runs /boards/operations/show-board.
"""
UI_RENAME = """## Dialog Rename

Given `item: string`.

1. [title] Text field for a title; initially the item's title.
2. [message] Initially hidden.
3. [save] Button "Save".
4. [cancel] Button "Cancel".

Events:
- [save:click] Runs /boards/operations/rename with:
  - `id`: `item`.
- [save:invalid-title] ./message shows "A title is not empty."
- [save:unknown] ./message shows "This item was deleted."; ./save
  disabled.
- [save:owner] ./message shows "This item is no longer yours.";
  ./save disabled.
- [save:renamed] Closes.
- [save:no-answer] ./message shows "Not saved, try again."
- [cancel:click] Closes.
- [title:escape] ./title empty.
"""
UI = "# UI\n\n" + UI_GENERAL + "\n" + UI_BOARD + "\n" + UI_RENAME
API = """# API

## General

- `visitor`: the visitor of the browser, by its session cookie.
- [malformed] A call with an input missing or not of its type: 422.
- [unauthenticated] 401, error `signed-out`.

## Rename

`PATCH /api/items/<id>` with `{"title": "Groceries"}` runs
/boards/operations/rename.

- [unknown] 404, error `unknown`.
- [owner] 403, error `not-yours`.
- [renamed] 200.

## Clean up sessions

[nightly] Every day at 03:00. Runs /accounts/operations/clean-up.

- [cleaned] Exit code 0.
"""


class Interfaces(Project):
    """ui.md and api.md: their sections, and one line per case run."""

    def setUp(self):
        super().setUp()
        self.write("docs/accounts/README.md", "# Accounts\n\nDepends on: none.\n")
        self.write("docs/accounts/operations.md", IF_ACCOUNTS)
        self.write("docs/boards/README.md", "# Boards\n\nDepends on: /accounts.\n")
        self.write("docs/boards/operations.md", IF_BOARDS)
        self.write("docs/ui.md", UI)
        self.write("docs/api.md", API)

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

    def test_an_event_tag_has_a_path(self):
        self.write("tests/test_ui.py", "# /ui/dialog-rename/save:click\n# /ui/page-board/data:no-answer\n")
        out = self.check("tests", code=1)
        self.assertNotIn("/ui/dialog-rename/save:click", out)
        self.assertNotIn("data:no-answer", out)
        self.assertIn("/ui/dialog-rename/save:renamed has no test", out)
        self.write("docs/notes.md", "# Notes\n\nSee /ui/dialog-rename/save:click: it runs.\n")
        self.assertNotIn("does not resolve", self.check("spec"))

    def test_each_case_of_a_run_has_its_line(self):
        self.assertIn("/ui/page-board: [data:unknown] is missing: each case of /boards/operations/show-board",
                      self.ui("- [data:unknown] ./title shows \"This board no longer exists.\"\n", ""))
        self.assertIn("/ui/dialog-rename: [save:owner] is missing",
                      self.ui("- [save:owner] ./message shows \"This item is no longer yours.\";\n"
                              "  ./save disabled.\n", ""))

    def test_an_outcome_is_a_case_or_reserved(self):
        self.assertIn("[save:invalid-name] is no case of /boards/operations/rename, "
                      "no-answer or invalid-<input>",
                      self.ui("[save:invalid-title]", "[save:invalid-name]"))
        self.assertIn("/ui/page-board: [data:gone] is no case of /boards/operations/show-board",
                      self.ui("- [data:shown]", "- [data:gone] ./title shows \"Gone.\"\n- [data:shown]"))

    def test_an_action_is_the_projects(self):
        self.ui("- [save:renamed] Closes.", "- [save:renamed] Closes.\n- [save:dblclick] Closes.", code=0)
        out = self.ui("[save:renamed]", "[save:renamd]")
        self.assertIn("/ui/dialog-rename: [save:renamed] is missing", out)

    def test_general_answers_an_inherited_case(self):
        self.assertIn("/ui/dialog-rename: [save:unauthenticated]: ## General answers this case",
                      self.ui("- [save:renamed] Closes.",
                              "- [save:renamed] Closes.\n- [save:unauthenticated] Closes."))
        self.write("docs/ui.md", UI.replace("- [unauthenticated] Goes to the page Sign in.\n", ""))
        self.assertIn("[save:unauthenticated] is missing", self.check("spec", code=1))

    def test_a_dialog_closing_runs_for_data(self):
        self.ui("- [arrive] Runs /boards/operations/show-board.\n", "", code=0)
        self.write("docs/ui.md", UI.replace("- [arrive] Runs /boards/operations/show-board.\n", "")
                   .replace("- [dialog:close] Runs /boards/operations/show-board.", "- [dialog:close] Closes."))
        self.assertIn("[data:…] follows no event running an operation", self.check("spec", code=1))

    def test_an_event_names_a_control_or_a_dialog(self):
        self.assertIn("[edit:click]: [edit] is no control of /ui/page-board",
                      self.ui("[rename:click]", "[edit:click]"))
        self.assertIn("[note:escape]: [note] is no control of /ui/dialog-rename",
                      self.ui("[title:escape]", "[note:escape]"))
        self.assertIn("[item:close]: [item] is no dialog of /ui/page-board",
                      self.ui("[dialog:close]", "[item:close]"))

    def test_a_cited_tag_is_of_its_section(self):
        self.assertIn("./cards is no element of /ui/page-board",
                      self.ui("./title and ./items show", "./title and ./cards show"))
        self.assertIn("./data:day is no event of /ui/page-board",
                      self.ui("the last ./data:shown", "the last ./data:day"))

    def test_brackets_only_define_a_tag(self):
        self.assertIn("[items]: brackets only define a tag; cite it by its path, ./items",
                      self.ui("./title and ./items show", "./title and [items] show"))
        self.assertIn("[rename:click]: brackets only define a tag; cite it by its path, ./rename:click",
                      self.ui("- [dialog:close] Runs /boards/operations/show-board.\n",
                              "- [dialog:close] Runs /boards/operations/show-board.\n"
                              "- [refresh] Runs /boards/operations/show-board after any of:\n"
                              "  - [rename:click].\n"
                              "- [refresh:unknown] ./title shows \"Gone.\"\n"
                              "- [refresh:shown] ./items show its result.\n"
                              "- [refresh:no-answer] ./title shows \"Not now.\"\n"))

    def test_a_relative_path_is_under_its_heading(self):
        self.write("docs/notes.md", "# Notes\n\n## Part\n\n### One\n\n- [a] A.\n- [b] Unlike ./a.\n\n"
                   "### Two\n\n- [c] Unlike ./b.\n")
        out = self.check("spec", code=1)
        self.assertNotIn("/notes/part/one/a does not resolve", out)
        self.assertIn("/notes/part/two/b does not resolve", out)

    def test_an_input_has_a_source(self):
        self.assertIn("/ui/dialog-rename: input id of /boards/operations/rename has no source",
                      self.ui(" with:\n  - `id`: `item`.", "."))
        self.assertIn("input visitor of /boards/operations/show-board has no source",
                      self.ui("- `visitor`: the visitor of this browser.\n", ""))
        self.assertIn("input id of /boards/operations/show-board has no source",
                      self.ui("At `/boards/<id>`.", "At `/boards`."))

    def test_the_sections_of_ui(self):
        self.assertIn('section "Rename" is General, Page <name>, Dialog <name> or Component <name>',
                      self.ui("## Dialog Rename", "## Rename"))
        self.assertIn("/ui/page-board: a page starts with At <route>.",
                      self.ui("At `/boards/<id>`.", "On `/boards/<id>`."))
        self.write("docs/ui.md", "# UI\n\n" + UI_BOARD + "\n" + UI_GENERAL + "\n" + UI_RENAME)
        self.assertIn("## General is the first section", self.check("spec", code=1))

    def test_a_ui_folder(self):
        (self.root / "docs/ui.md").unlink()
        self.write("docs/_ui/README.md", "# UI\n\n- [Page Board](page-board.md)\n  - [Dialog Rename](dialog-rename.md)\n")
        self.write("docs/_ui/general.md", "# General\n\n" + UI_GENERAL.split("\n", 2)[2])
        self.write("docs/_ui/page-board.md", "# Page Board\n" + UI_BOARD.split("\n", 1)[1])
        self.write("docs/_ui/dialog-rename.md", "# Dialog Rename\n" + UI_RENAME.split("\n", 1)[1])
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("tests/test_ui.py", "# /ui/page-board/data:shown\n# /ui/readme\n")
        out = self.check("tests", code=1)
        self.assertIn("/ui/readme does not resolve", out)
        self.assertNotIn("/ui/page-board/data:shown", out)
        self.write("docs/_ui/dialog-rename.md", "# Dialog Rename\n" +
                   UI_RENAME.split("\n", 1)[1].replace("- [save:renamed] Closes.\n", ""))
        self.assertIn("/ui/dialog-rename: [save:renamed] is missing", self.check("spec", code=1))

    def test_a_follow_up_has_its_own_outcomes(self):
        follow = ("- [dialog:close] Runs /boards/operations/show-board.\n"
                  "- [refresh] Runs /boards/operations/show-board after any of:\n"
                  "  - ./rename:click;\n"
                  "  - /ui/dialog-rename/save:renamed.\n"
                  "- [refresh:unknown] ./title shows \"Gone.\"\n"
                  "- [refresh:shown] ./items show its result.\n"
                  "- [refresh:no-answer] ./title shows \"Not now.\"\n")
        self.ui("- [dialog:close] Runs /boards/operations/show-board.\n", follow, code=0)
        self.assertIn("/ui/page-board: [refresh:shown] is missing",
                      self.ui("- [dialog:close] Runs /boards/operations/show-board.\n",
                              follow.replace("- [refresh:shown] ./items show its result.\n", "")))
        self.assertIn("./rename:gone is no event of /ui/page-board",
                      self.ui("- [dialog:close] Runs /boards/operations/show-board.\n",
                              follow.replace("  - ./rename:click;", "  - ./rename:gone;")))
        self.assertIn("/ui/dialog-rename/save:gone does not resolve",
                      self.ui("- [dialog:close] Runs /boards/operations/show-board.\n",
                              follow.replace("save:renamed.", "save:gone.")))

    def test_an_outcome_runs_no_operation(self):
        self.assertIn("[data:shown]: an outcome runs no operation: a follow-up does",
                      self.ui("./title and ./items show its result.",
                              "./title and ./items show its result; runs /boards/operations/show-board."))

    def test_arrival_and_a_dialog_closing_run_one_operation(self):
        self.assertIn("/ui/page-board: arrival and a dialog closing run the same operation",
                      self.ui("- [dialog:close] Runs /boards/operations/show-board.",
                              "- [dialog:close] Runs /boards/operations/rename."))

    def test_a_component_raises_its_values(self):
        dialog = """## Dialog Rename

Given `item: string`.

1. [form] Component Title form.
2. [message] Initially hidden.

Events:
- [form:submit] Runs /boards/operations/rename with:
  - `id`: `item`.
- [form:unknown] ./message shows "This item was deleted."
- [form:owner] ./message shows "This item is no longer yours."
- [form:renamed] Closes.
- [form:no-answer] ./message shows "Not saved, try again."

## Component Title form

1. [title] Text field.
2. [ok] Button "OK".

Events:
- [ok:click] Raises submit with ./title.
"""
        self.write("docs/ui.md", "# UI\n\n" + UI_GENERAL + "\n" + UI_BOARD + "\n" + dialog)
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/ui.md", "# UI\n\n" + UI_GENERAL + "\n" + UI_BOARD + "\n"
                   + dialog.replace(" with ./title", ""))
        self.assertIn("input title of /boards/operations/rename has no source", self.check("spec", code=1))

    def test_tests_cite_in_comments(self):
        self.write("tests/test_ui.py", 'route = "/ui/nowhere"\n'
                   'x = 1  # /ui/page-board/data:shown\n'
                   '# a route, "GET /ui/quoted"\n'
                   '/* /ui/gone\n   /ui/also-gone */ y = "/ui/code"\n'
                   'run(cmd --path /ui/flag)\n')
        out = self.check("tests", code=1)
        for quiet in ("/ui/nowhere", "/ui/quoted", "/ui/code", "/ui/flag", "/ui/page-board/data:shown "):
            self.assertNotIn(quiet, out)
        self.assertIn("/ui/gone does not resolve", out)
        self.assertIn("/ui/also-gone does not resolve", out)

    def test_each_case_of_a_call_has_its_line(self):
        self.assertIn("/api/rename/owner is missing: each case of /boards/operations/rename has its line",
                      self.api("- [owner] 403, error `not-yours`.\n", ""))
        self.assertIn("/api/clean-up-sessions/cleaned is missing",
                      self.api("- [cleaned] Exit code 0.\n", ""))

    def test_a_call_answers_only_cases(self):
        self.assertIn("/api/rename/gone is no case of /boards/operations/rename",
                      self.api("- [renamed] 200.", "- [renamed] 200.\n- [gone] 410."))
        self.assertIn("/api/rename/unauthenticated: ## General answers this case",
                      self.api("- [renamed] 200.", "- [renamed] 200.\n- [unauthenticated] 401."))

    def test_a_call_starts_with_its_binding(self):
        self.assertIn("/api/rename: a call starts with its binding, then runs <operation>.",
                      self.api("runs\n/boards/operations/rename.", "calls the rename."))

    def test_an_api_folder(self):
        (self.root / "docs/api.md").unlink()
        self.write("docs/_api/general.md", "# General\n\n" + API.split("## General\n\n", 1)[1].split("## Rename")[0])
        self.write("docs/_api/rename.md", "# Rename\n\n`PATCH /api/items/<id>` runs /boards/operations/rename.\n\n"
                   "- [unknown] 404.\n- [owner] 403.\n- [renamed] 200.\n")
        self.write("docs/_api/clean-up-sessions.md", "# Clean up sessions\n\n[nightly] Every day. "
                   "Runs /accounts/operations/clean-up.\n\n- [cleaned] Exit code 0.\n")
        self.assertIn("All checks pass.", self.check("spec"))
        self.write("docs/_api/rename.md", "# Rename\n\n`PATCH /api/items/<id>` runs /boards/operations/rename.\n\n"
                   "- [unknown] 404.\n- [renamed] 200.\n")
        self.assertIn("/api/rename/owner is missing", self.check("spec", code=1))

    def test_an_operation_cites_no_interface(self):
        self.write("docs/boards/operations.md", IF_BOARDS.replace(
            "When no item has `id`.", "When no item has `id`, as /api/rename/unknown says."))
        self.assertIn("/api/rename/unknown: an operation never cites an interface",
                      self.check("spec", code=1))


if __name__ == "__main__":
    unittest.main()
