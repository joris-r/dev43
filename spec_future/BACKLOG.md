# Backlog

## Tooling

Before the commands below, in this order:

1. Test the five fixes of `open`, `save` and `close` that no test covers
   (`tests-only`): a patch that names a path with `..`; one that writes
   through a symbolic link; text before the first change of a patch;
   `open ""`; a folder of the specification replaced by a symbolic link.
2. Make the tests faster: 46 s for a budget of 1 min. First lead: the tests
   that interrupt a command, each one long test that runs it once per step.

## Specify the existing commands

Before planning each: try the command on unusual cases in a throwaway
repository.

1. `integrate` and `render`: the other commands on patches. With them:
   - write the accepted exception to the exact return: with git set to
     convert line endings, a file that mixes two kinds comes back with one;
   - `open` names the files outside the specification folder that a patch
     changes, or refuses the patch: today `save` drops them silently.
2. `tests` and `impacted`: the citations of the tests.
3. `recite`: the citations whose path moves.

## Once the commands are specified

1. Write the threat model. Is a patch received from someone else trusted? If
   not: opening it writes only in the specification folder.
2. Refuse a Python older than 3.12 with a clear message.
3. Write performance.md: the sizes and the response times.
4. Protect the ignored files of the user in two rare cases:
   - a patch changes a `.gitignore` of the specification folder, so that one
     becomes visible: `save` or `close` removes it, its content being kept
     in the patch or behind the recovery command;
   - one is created, while a patch is open, where `save` or `close` puts an
     older file back: it is overwritten, and lost.
