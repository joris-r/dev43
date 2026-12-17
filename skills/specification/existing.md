# Specifying existing code

Topics for a `specify-existing` increment: it specifies a zone of
existing behavior without changing it. They add to the Specification
skill.

## Exploration

1. Agree on the zone with the human: it becomes a domain of `docs/`,
   or sections of its documents.
2. List the entry points of the zone from the code. The human states
   claims about the zone: types, operations, what the user sees,
   who may run each operation, what is sensitive.
   Do not draft them from the code: it shows what the software does,
   not what was intended. Help with questions.
3. Look for counterexamples to each claim in the code and tests, and
   raise them one per message. The human rules on each:
   - a bug: propose an entry in `docs_future/BACKLOG.md` to fix it;
   - an exception: specified, or stated as unspecified;
   - a wrong claim: refined.
4. Point out behavior of the zone the claims leave out only if the
   human would likely care (silver rule); they decide.

"Write the threat model" is a `specify-existing` increment on
`security.md`, whether the specification is complete or partial, with
its Exploration as a gate: list the entry points and boundaries from
the code; the human states the assets, the actors and the risks they
accept.

## Production

The change holds the claims, as refined, and is closed like any
other. A case the human leaves open is a case of its own, saying
`unspecified`: ``2. [above-999] When `number` is above 999:
unspecified.`` Outside the zone, everything stays unspecified. No code
changes.
