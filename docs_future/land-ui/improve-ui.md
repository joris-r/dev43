# Dev43 v5: what to improve in ui.md

Dec 22, 2026 · @Joris

The v5 structure of `ui.md` holds. What it lacks is mostly meaning, not form: it says what is on display while a run waits, but not what happens if the user acts meanwhile.

Points 1 to 4 are settled in
[docs/specification/ui.md](../../docs/specification/ui.md), its
grammar and its semantics; point 5 in the skills, `check.py`, and the
soundness checks [double-run] and [refresh].

In order of priority:

1. Define pending runs. This is the only point that causes real bugs.
2. Give pages, dialogs and components the same rules.
3. Let the holder close what it holds, and let a dialog raise events.
4. Shorten repeated outcomes, without hiding any case.
5. Bring the agent-facing skill level with `docs/specification/ui.md`.

Basis: v5 at 5.0.0-beta.43, the `_ui/` of [tool-lending](https://github.com/joris-r/tool-lending/tree/main/docs/_ui), and a trial rewrite of the Occurrence menu of [Gilda](https://github.com/joris-r/gilda/blob/main/docs/planning/ui.md) in v5 form. The bugs below were found by reading, not by running the software.

## 1. Define pending runs

Three cases in tool-lending are open today:

- **Double click on “Register anyway”** stores the member twice.
- **Double click on “Register member”** can show the namesake warning about the member just created.
- **Remove, then Cancel before the answer** can leave the removed member in the list: the page refreshes when the dialog closes, perhaps before the removal is done.

Proposed defaults, stated once in `dev43:core`:

- **Action on a control:** while its run waits, the same control does nothing.
- **Any other trigger** (`arrival`, a timer, a follow-up): it starts a new run, and the answer of the earlier one is ignored. Dropping the new trigger instead would leave the screen stale.
- **Section left or closed:** a late outcome changes nothing in it, but still triggers the follow-ups of other sections.
- **“The last `./show/result`”:** the outcome of the run started last, among those not ignored.

A section overrides a default under `Statements:`. Gilda needs it: a preference cell must accept a new choice while the previous one is being saved.

With these defaults, the third bug still needs one line in Page Association, a trigger on `/ui/dialog-member-removal/remove-click/removed`.

## 2. One kind of section, three names

Page, dialog and component are the same thing with different properties. Keep the names, which help the reader, and drop the rules reserved for one kind:

- **`Route:`** the section has an address: a page.
- **`Given:`** it receives values: a dialog or a component.
- **Opened and closed** by its holder: a dialog.
- **`arrival`** each time the section comes on display. Today it is defined for pages only, so a dialog that loads its content has no trigger. No new keyword is needed.

## 3. Values go down, events go up, the holder decides

In the trial rewrite, the menu could not close its own confirmation. The confirmation had to watch the menu’s outcomes and close itself, which took three extra events that are hard to follow.

- **The holder closes what it holds:** add `closes ./<dialog>`.
- **A dialog may raise events,** as a component does, with or without values.
- **A held section never cites its holder.** It only raises events.
- **`Given:` values are live or fixed:** say which. Live lets the holder pass a message down.

A confirmation then becomes a small reusable dialog, and its holder runs the operation:

```
- [confirmed] On confirmed from ./confirmation:
  - runs /planning/operations/register with `replacing` from
    ./registration

  Outcomes:
  - [taken]
    - closes ./confirmation
    - ./message shows "Someone took this slot in the meantime."
```

## 4. Shorten outcomes without hiding cases

The same generic error is written 28 times in the trial rewrite, and `No answer:` appears 10 times in tool-lending.

Rule for any shortcut: `check.py` can expand it into the long form. The meaning stays unique, every case stays visible, and every path stays citable.

- **Grouped tags,** for cases with the same outcome:

```
  Outcomes:
  - [member], [other], [not-member]
    - ./message shows "Something went wrong. Try again."
```

- **A shared `No answer:`** in the anonymous section, which a run may override. This fits commit [03c7c89](https://github.com/joris-r/dev43/commit/03c7c89c781eb00067323277c85fe27ae7d1ab03): the clause carries the meaning, and the project still chooses the tag. Since each section has its own message element, the shared outcome needs a common name for it, such as `./message`.
- **Outcomes that cannot happen.** The room booking example already writes `[!invalid]`, then “nothing” and why. Make this an official form in the skill.

Avoid “all other cases”. It is the shortest form, but a case added later would be swallowed silently.

## 5. Align the skill and the checks

**Skill.** `docs/specification/ui.md` says that opening a dialog starts its elements from their initial values. `skills/specification/ui.md` does not, and the agent reads the skill. The rule matters: it makes three of Gilda’s v4 rules nearly unnecessary.

**Script.** The trial rewrite passed `check.py` while using `arrival` in a dialog, `raises` from a dialog, and a dialog citing its holder. Once the rules are settled, the script should check them.

**Soundness.** Add one check, \[overlap\], for each run of the UI. What is on display if, before the answer:

- its trigger fires again;
- its section is closed or left;
- another event changes the same elements?

The three tool-lending cases are ready-made entries for the soundness eval suite already in the v5 backlog.

## Decisions to make

- Are `Given:` values live for every section, or fixed when a dialog opens?
- Should a control be visibly disabled while its run waits, or only ignore the action? The first is a display rule, the second is not.
- Which of these must land in 5.0? Points 1 to 3 change what a specification means, so they are cheaper before the release. Point 4 can wait for 5.1, since the long form stays valid.

**Test before release:** rewrite the Occurrence menu again with points 1 to 4. The first trial took about 1,200 words, against 900 in v4. It should come out shorter, with no event that only exists to close a dialog.
