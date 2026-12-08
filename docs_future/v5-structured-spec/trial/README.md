# Trial on Minikan

Stage 1: does the structure read better? Minikan's specification
(Dev43 4.10.0), rewritten by hand. Compare with `minikan/docs/`:
only the files here change.

## Reading test

1. What happens when a user moves a card of another user? And with
   a position of `1.5`?
2. Review the Board screen and its Actions menu.

## Findings

Problems of the candidates:

1. H, inherited cases tested on each extension: access goes from 5
   test paths to 47. 16 of them cannot be tested: `first` and
   `malformed` on the 8 operations without a body.
2. A does not apply: Minikan sets the refusal's status and message,
   and its place, after the session and before `unknown`. It stays a
   rule of the project, applied in `Signed-in request` and `Log in`.
3. A, H: nothing says how an extension narrows an inherited input.
   `Item request` has `id`, each operation only says which kind.
4. E: no keyword for no answer. `refused` is written "or no answer".
5. E: the tag often repeats the case, `[accepted:accepted]`.
6. G: splitting contents from their rules multiplies tags, and a
   rule loses its place beside what it governs (Move dialog).

What fits well:

- H, I: every operation's header says who may run it.
- C: Delete, focus after a move, the move's clamping.
- J: Minikan already states these displays once.

Not exercised: same-name extension, triggers, K.

## Changes of meaning

- `owner-column`, `unknown-column`: new cases of Move card.
- `Item`, `Position`: new concepts of the model.
- Move's `clamped` case becomes the `target` definition.
- General's `session` case becomes the `session` input.
