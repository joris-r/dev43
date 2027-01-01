# check.py: operations

Initial state:
- [none-open] No patch is open.

## Open patch

Puts a patch of a feature in the specification folder, to read or edit it.

Inputs:
- `name: string`, the name of a feature.
- `number: optional /model/number`

Definitions:
- [target] `target(
    number: optional /model/number,
    patches: list of /model/patch
  ): /model/number`:
  `number` when given; otherwise the number of the first of `patches`, or 1
  when there is none.
- [earlier] `earlier(
    number: /model/number,
    patches: list of /model/patch
  ): list of /model/patch`:
  those of `patches` whose number is under `number`.
- [covered] `covered(
    ignored: set of string,
    names: set of string
  ): set of string`:
  the paths of `ignored` that are equal to a path of `names`, or of which one
  is a folder on the way to the other.

Cases:
1. [already-open] When `state.open-patch` is not `none`:
   - Result: `open: /model/open-patch`, `state.open-patch`.
2. [unknown] When no feature is named `name`.
3. [staged] When `state.staged` is not `state.committed`.
4. [unresolved] When `unresolved(state.specification)` is not empty:
   - Result: `files: set of string`, `unresolved(state.specification)`.
5. [blocked] When `clashing(state.specification, earlier(target(number, <feature>.patches), <feature>.patches))`
   is not `none`, `<feature>` being the feature named `name`:
   - Result: `patch: /model/patch`, that clashing patch.
6. [ignored] When `covered(state.ignored, <names>)` is not empty, `<names>`
   being the paths of the files of `<start>` and of `<opened>`, as
   /operations/open-patch/opened defines them:
   - Result: `files: set of string`, `covered(state.ignored, <names>)`.
7. [opened] Otherwise, `<feature>` being the feature named `name`, `<number>`
   `target(number, <feature>.patches)`, and `<start>`
   `all-applied(state.specification, earlier(<number>, <feature>.patches))`:
   - Effect:
     - the specification is `<opened>`:
       - `<start>` when the feature has no patch `<number>`;
       - `applied(<start>, <patch>)` when it has one, `<patch>`, and this is
         not `none`;
       - otherwise `<start>` with the changes of `<patch>` that find their
         place, each other one being left in an unresolved file, in conflict
         markers or in a `.rej` file beside the file it changes;
     - the open patch has `name`, `<number>`, the specification as its
       `before`, `<start>`, and the stage `editing: <opened>`;
     - the staged specification is `<start>`, where each file that `<opened>`
       adds is marked as new, without its content: `git diff` shows the
       change of the patch alone.
   - Result:
     - `opened: /model/open-patch`, the open patch;
     - `unresolved: set of string`, `unresolved(<opened>)`.

## Save patch

Writes the edits into the open patch.

Cases:
1. [none-open] When `state.open-patch` is `none`.
2. [stopped] When `state.open-patch.stage` is not `editing`.
3. [gone] When no feature is named `state.open-patch.name`.
4. [unresolved] When `unresolved(state.specification)` is not empty:
   - Result: `files: set of string`, `unresolved(state.specification)`.
5. [saved] Otherwise, `<open>` being `state.open-patch`, `<feature>` the
   feature named `<open>.name`, and `<later>` the patches of `<feature>` whose
   number is over `<open>.number`:
   - Effect:
     - the patch `<open>.number` of `<feature>` has
       `difference(<open>.start, state.specification)` as its `change`; it is
       deleted, or not created, when this is empty;
     - `<later>` are replaced by `rebased(state.specification, <later>)`;
     - the specification is `<open>.before`;
     - the staged specification is `state.committed`;
     - no patch is open.
   - Result:
     - `saved: /model/open-patch`, `<open>`;
     - `empty: boolean`, whether the patch has no change left;
     - `emptied: list of /model/number`, the numbers of `<later>` that
       `rebased(state.specification, <later>)` no longer has;
     - `clashing: optional /model/patch`,
       `clashing(state.specification, <later>)`.

## Close patch

Ends the edition without saving it.

Cases:
1. [none-open] When `state.open-patch` is `none`.
2. [closed] Otherwise, `<open>` being `state.open-patch`:
   - Effect:
     - the specification is `<open>.before`;
     - the staged specification is `state.committed`;
     - no patch is open.
   - Result:
     - `closed: /model/open-patch`, `<open>`;
     - `discarded: optional /model/specification`, the first that holds:
       1. `<edited>` when `<open>.stage` is `ending: <edited>`;
       2. `none` when `state.specification` is `<open>.before`, or when
          `<open>.stage` is `editing: state.specification`;
       3. otherwise `state.specification`.
