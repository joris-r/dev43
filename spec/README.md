# check.py: index

`check.py` is a deterministic program that supports the Dev43 process. Its
main purpose is to report the errors of a project, by applying the systematic
rules of Dev43 to the project's files. It also handles the patches of the
future features. It serves the agents that follow the process, and the human
through the commands of the plugin. It runs on the user's machine, with their
rights: the files of the project are trusted, and what it must protect is the
user's uncommitted work.

Non-goals:
- Correcting the errors it reports. It may still help a migration, e.g. by
  rewriting the citations of the tests whose path moves.
- Checking a project that does not follow Dev43, or follows an older form of
  it: on an older form, it only reports the gap to the current one.

Documents:
- [model.md](model.md): the data of the project that the script handles.
- [operations.md](operations.md): what the commands do to it.
- [api.md](api.md): the command lines and their answers.
- [protocols.md](protocols.md): what follows a command that stops halfway.
- [scenarios.md](scenarios.md): typical use.
- [technical.md](technical.md): how it is built and tested.
- [security.md](security.md): the threat model.
