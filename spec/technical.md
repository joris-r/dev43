# check.py: technical

Stack:
- Python 3.12 or later, with its standard library only.
- git, the only program it starts.
- Linux; macOS and Windows are not tested.
- It is shipped in the Dev43 plugin, whose skills and commands run it in the
  git repository of the user's project. `.dev43.toml`, at the root of that
  project, is its only configuration.

Architecture:
- The script is one file, `scripts/check.py`, and its tests are in `tests/`.

Conventions:
- The findings depend only on the files and the git repository of the project,
  and on the arguments: the script uses no network, no clock, no random value
  and no LLM.

Test levels:
- Command: `unittest`, running the script as a separate process on a temporary
  git repository; it observes the output, the exit code, the files and the git
  repository, and cannot observe another system or version of Python or git.

Test budget:
- Command: at most 2 min on the developer's machine.

Checks:
- Full: `python3 -m unittest discover tests`, running every test.
- Impacted: `python3 -m unittest tests.test_check.<Class>.<test>`, running the
  tests it is given.
