# Framing

Topics for an increment that sets or changes the project's purpose,
stack or conventions. They add to the Specification skill.

## Exploration

Discuss first, before the scope:

1. Purpose: what the software is for, for whom, the main use cases.
2. Constraints: technical, legal, platform, budget, hosting.
3. Security context: the exposure and the sensitive data, with the
   legal constraints. One point: it sets the depth of the threat
   model, whose threats come later, with the features. When it
   changes on a project with a threat model, propose again each
   `Accepted:` ruling of `security.md` in the new context (e.g. the
   service goes public): the human rules each again.
4. Out of scope: what it will explicitly not do.
5. Stack: the structuring choices (language, framework, database).
   Raise a real trade-off when there is one; build a throwaway preview
   (see the Specification skill) if a choice needs evidence.
6. Conventions: repo layout, naming, the tests (their levels, their
   budget, their checks),
   whether the specification states the messages the user sees, and
   repository files. Most are choices you can make with confidence:
   make them in Production rather than asking.

On a project already framed, raise only the topics the change touches.

On the first increment of a project without source code, the scope
is the trivial feature the plan set (see `dev43:planning`, Scope). The
purpose and constraints discussed here go in `docs/README.md`; the
specification covers the trivial feature alone, and the real features
wait in the backlog.

On existing code (`Dev43-Specification: partial`), the stack and
conventions already exist: read them from the project and propose
them, rather than comparing options. Raise only what the code cannot
tell (e.g. a convention it breaks often). The scope is
the `technical.md` of the root alone, with no feature; a change to the stack
or conventions is a later increment.

## Production

- When the `technical.md` of the root is empty, the change writes it in
  full: the stack, the parts and their channels when there are several, the
  conventions, and
  the tests: their levels, a budget per suite, and the Full check, with
  the dependency audit of the stack when the software is exposed. Decide
  only what is costly to change later.
  On existing code, it describes them as they are.
- Write `docs/README.md`: the description and the non-goals, i.e. what the
  software is for, for whom, its security context, and what it is not
  for; the documents. A new project has no domain: its root is the top
  level.
- Leave `docs/security.md` empty. On existing code, "write the threat
  model" waits in the backlog.
- Add to `docs_future/BACKLOG.md` the entry `- Write performance.md:
  the sizes and the response times.`; the human takes it up or drops
  it.
- Write or update the project's `README.md`: a few lines on what the
  software is for, and how to run it and its tests. It is context, not
  specification: no tags.
