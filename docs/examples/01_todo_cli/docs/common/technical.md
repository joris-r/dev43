# Common: technical

Stack:
- Python 3.12, standard library only.
- Installed as a `todo` command.
- Tasks are stored in one JSON file, `~/.todo.json`, created on first
  write.

Test levels:
- Command: unittest, running the `todo` command on a temporary file;
  it observes the output, the exit code and the stored tasks.

Test budget:
- Command: at most 30 s.

Checks:
- Full: `python3 -m unittest`.
