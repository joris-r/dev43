# check.py: scenarios

## Repairing a patch during another increment

Start:
- The feature `tags` has two patches, each changing the same line of the
  specification in turn.
- The user has changed this line in the specification to one that is in
  neither patch, not staged.

Steps:
1. The user opens `tags`: the first patch is opened, with changes left to
   resolve.
2. They save: refused, naming the file to resolve.
3. They resolve the file with a line that is in neither patch, and save: the
   second patch no longer applies.
4. They open the second patch, resolve the file, and save: no patch is named
   as no longer applying.
5. They open the second patch again: nothing is left to resolve.
6. They close it: the specification holds their change of the line, not
   staged, and nothing else.
