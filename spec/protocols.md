# check.py: protocols

## Restoring the specification

A command that edits a patch changes many files, and may stop before its end:
it is killed, or git fails.

Goal:
- Once /operations/close-patch/closed or /operations/save-patch/saved is
  answered, the specification is what it was before the opening.

How:
1. /operations/open-patch records the open patch, at the stage `opening`,
   before it changes the specification or the staged one.
2. /operations/save-patch and /operations/close-patch record the stage
   `ending` before they change anything, and erase the open patch last. A
   closing at the stage `ending` keeps the one recorded.
3. /operations/close-patch gives its answer before it erases the open patch.
4. Each patch is replaced in one step: a stop leaves the old one or the new
   one.
5. The contents that the open patch records stay in git as long as it is
   there, also after `git gc`.
6. After a stop, /operations/save-patch/stopped refuses, and
   /operations/close-patch is the way out.

Breaks:
- [open-stopped] An opening stops before its end: closing brings the
  specification back.
- [save-stopped] A save stops before its end: closing brings the
  specification back, and gives the edits.
- [close-stopped] A closing stops before its end: closing again brings the
  specification back, and gives the edits.
- A save stops once it has written patches. Accepted: closing leaves them as
  they are.
