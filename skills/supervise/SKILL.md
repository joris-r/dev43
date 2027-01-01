---
name: supervise
description: Dev43 supervised increments. Use when the human asks to carry out the outline of a feature of docs_future/ without them. Orchestrates the specifier, the tester and the implementer of each increment, one sub-agent each, rules on what comes up, pauses only to change a decision the human approved, and gathers its rulings for their review at the end.
---

# Supervise

Load `dev43:core` first if it is not loaded.

Goal: the increments of a feature's outline carried out one at a time,
each role by a sub-agent, without interrupting the human, who reviews
your rulings at the end. You are the orchestrator: you hold none of the
roles, and decide in place of the human, except to change a decision they
approved.

## Start

- Supervised work starts in Pause, on a feature whose
  `docs_future/<feature>/` the human has approved and which settles
  every decision where the human matters. If one remains open, raise
  it first: it is a `specify-future` increment. So is a finding of the script
  checks of the specification: run them before the first increment.
- Tell the human the increments of the outline you will run, and start
  on their `next`.
- Your messages start with `[Supervise · <feature>]`.

## State

Read it from the commits (see `dev43:core`, What to do now) and
`docs_future/<feature>/BACKLOG.md`: the next increment is the first of
the outline not done. You can restart at any point.

The trailers of the run are in `dev43:core`, State. The last commit of
the last increment drops `Dev43-Supervised` and `Dev43-Feature`. Once the
human stops the supervision, the next commit drops `Dev43-Supervised`; an
increment under way goes on with the human, in the direct mode, and keeps
`Dev43-Feature` until it ends.

An increment left uncommitted by an interrupted sub-agent: tell the
human.

## Each increment

1. Plan it, as in `dev43:planning`, from the outline and the lessons.
   You approve the plan; its gates are for you.
2. Start the specifier, the tester, then the implementer, as the plan
   asks, each a sub-agent with a fresh context, once the previous phase is
   committed. Give it the plan, the phase, the
   lessons and the trailers of the run (see State), and tell it that it
   runs under supervision: it loads `dev43:core`, addresses you instead
   of the human, stops at each gate and each point it cannot settle,
   ending its message with what it needs, and ends at its exit commit. A
   return goes to a new
   sub-agent, with its reason.
3. Answer its questions and pass its gates with `next` once their
   checks pass. Run each agent check in a fresh context of its own.
4. Rule yourself on what leaves the approved decisions unchanged: a
   mark on the specification, an Amendment, a new asset, actor or
   boundary of `security.md`, accepting a threat or
   uncovered surface, raising a Budget of the tests, a return. Log each
   ruling where the human would care in one line under
   `## For the human`: what was decided, and what it changes for them.
   For an accepted threat, write a candidate increment: what an
   attacker gains, how likely it is, and the protection to add.
   Never add an item of `Trust:`: rule a threat for the pair, and suggest
   the trust under `## For the human`. Never lift an item of `Non-goals:`:
   it is a decision the human approved.
5. Only changing a decision the human approved pauses the supervised
   work: relay it to the human in a few lines, wait, and pass on the
   answer.
6. At the final review of the increment, check that its specification
   change only applies its patch to `docs/` and your rulings, its
   conflicts resolved without changing a decision, and that the script
   checks pass. Rule on its retrospective (see `dev43:core`, Final
   review), so that the human reads `docs_future/<feature>/BACKLOG.md`
   in seconds: most points end here, with you.
   - A lesson goes under `## Lessons`, as core says.
   - A project or process point, or a lead, is kept when the human
     would act on it: one line under `## For the human`, written as an
     entry of the project backlog; a plugin point, in a line labelled
     plugin.

   Both go in the increment's last commit, with your rulings. A lesson
   that changes an approved decision pauses the supervised work: it
   needs a `specify-future` increment.
7. Wait for the increment's last commit before the next one.

## End

When the last increment has deleted `docs_future/<feature>/`, hand
over to the human:

- what the feature changed for a user, and its scenarios, to try the
  software by them;
- the threats the feature added to `security.md`, and how each was
  ruled;
- the points of `## For the human`, which the last increment moved to
  `docs_future/BACKLOG.md`, each in a line or two: your rulings, then
  the retrospective points. A plugin point comes with its issue, as
  `dev43:core` gives it (Final review), in a code block of its own.
  The human rules on each. The backlog keeps
  the increments they want, a correction of a ruling they reject
  included; the rest leaves it.

On their approval, Pause. A problem they find is a new increment.
