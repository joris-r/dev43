# Dev43 review: drawbacks seen on tool-lending

A review of the Dev43 process (5.0.0-beta.8) through this project, one
drawback at a time. The features of the app are out of scope.

## 1. Process upkeep — dismissed

About a third of the commits and of the spec churn were form migrations.
This is beta-testing overhead of the v5 form, not a cost of the method;
a migration skill will carry v4 → v5. Open question: will the v5 form
hold on bigger projects (gilda: ~3,100 lines of v4 spec, 661 commits)?

- Domains with checked dependencies, layout-independent paths
  (split-ui moved ~830 lines without touching a citation) and operations
  as ordered cases should scale.
- Not a concern: UI, security and technical can belong to a domain, and
  scenarios can be split into `_scenarios/`. Operations are atomic by
  Dev43's rules, resolved in the interfaces in gilda without trouble.

## 2. UI repetition — parked

Line count is not the metric: readability is. View/Events is the main
gain of v5 over the dense v4 `ui.md`, and must be kept. But the UI grows
fastest, and the form has no device to factor repetition (`patterns.md`
covers only the model and the operations). Three options:

- (a) **Shared outcomes in a page.** A `### Outcomes` group defines an
  outcome once, e.g. `[signed-out]` (3 times on page-association, twice
  on page-my-associations); an event cites it:
  `- [signed-out] ./outcomes/signed-out`. Pure reference: nothing
  overrides, and closure still sees a display for every case. Open: a
  test cites it once per event, or once per page. Recommended first.
- (b) **Triggers that bind inputs.** Register and Confirm run the same
  operation and differ only by `confirmed`; one event with two triggers
  would carry them. Merging forces a ruling on their accidental
  differences (an invalid value hides the namesake text in one, not in
  the other).
- (c) **Cross-page conventions** in `_ui/general.md`, e.g.
  `invalid-<x>` shows the rule of its form, `no-answer` shows that the
  action cannot be done for now. Risky: a default an event may deviate
  from breaks "nothing overrides", and an omitted outcome hides from
  the reader of the event what happens on each case. Only if
  repetition across pages proves heavy.

## 3. Closure pushes definitions toward algorithms — proposal agreed

The **base slug** in `docs/model.md` is an algorithm in prose (lower
case, strip diacritics, runs to `-`, cut to 60, fall back to
`association`). Two costs:

- It is still not closed: the implementation had to settle combining
  marks on non-letters, letters whose diacritic does not decompose, and
  non-ASCII digits (`65eed36`). The detail moved the open edge cases
  deeper, it did not remove them.
- The detail spreads: the `-<n>` suffix became a security fact, and
  `[!name-probing]` has to accept leaking how many associations share
  a base slug.

The human cares about properties (readable, ASCII, bounded, unique,
stable, derived from the name), not steps such as the cut at 60.

**Proposal:** allow a definition by properties, after B's
`ANY x WHERE P`:

- the definition names a value by the properties it meets, e.g. the
  **new slug** of a name: a slug no association has, derived from the
  name, with the invariants of the slug's form;
- an example only where a scenario or an interface needs an exact
  value, e.g. `Outils partagés` gives `outils-partages`;
- closure holds: tests check the properties, and refinement lets the
  code choose the algorithm;
- the soundness check treats it as a choice: the obligation is that
  some value meets the properties in every state (feasibility), as for
  B's `ANY`;
- guidance for the author: state steps only when the human would look
  at a result and object to it; otherwise state properties.

**Done in v5:** a definition stays a function; by properties, it is a
condition on a value, and the effect takes any value that meets it.

## 4. Test volume — concept kept, metrics wanted

Test suites are ~4,700 lines for ~4,200 of code; AssociationPage has
866 lines of tests for 193 of code. Conclusions:

- The concept holds: the specification is how the human controls the
  content of the tests; every tag goes into a test. The precise test
  policy is a project decision, not Dev43's.
- No more checking: the existing agent check of tests is enough, and
  more checks only grow the suite (agents add, never remove).
- The main pain, time, is addressed by the test budgets of v5.
- The specification makes pruning possible at any time: an agent can
  prune, refactor or extend the suite against it.
- Designing a good test policy is fundamentally hard, maybe harder than
  the software; Dev43 cannot settle it for every project. What it can
  give is feedback.

Candidate metrics, all report-only, measured here as a first sample:

- **Citations per tag**, from the tests' comments. Here: 231 paths
  cited, 98 once, 69 twice; a tail of hubs, `/ui/component-header/events/account`
  12 times, `/api/general/refused` 11. A hub is a pruning candidate, or
  a shared behaviour tested again on every page.
- **Test lines per spec line, per increment**, from the phase commits
  (`[<inc>] Specification` vs `[<inc>] Tests`), lock files excluded.
  Here, feature increments are steady: accounts 2.3, create-association
  2.3, members-registering 2.6. A rising ratio signals bloat.
- **Suite time against its budget**, per level: already in v5.

Where they could live: `check.py tests` printing the distribution and
the hubs; the ratio and the time in the retrospective of each
increment, which already covers technical debt.

Caveat: a metric from line counts must exclude the patches of
`docs_future/*/N.patch` and the lock files; both inflate the history
(the framing tests commit is 5.7k lines, almost all lock files).

## 5. Writing ahead — dismissed, a strength

The suspicion was double work: members was written ahead (an 846-line
patch) and landed in the next increment. Measured, it was not: the
landed spec differs from the patch's result by 16 lines, four real
refinements (ASCII digits in the base slug, the scenario's slug, the
document title of Page Association, the name-probing ruling), plus
the `migrations.md` its recorded lesson called for.

How it was used: during the specification of register-members, the
need for the new v5 `migrations.md` appeared. The specification was
saved into `docs_future/`, the migration document was worked on, then
the specification was opened again to finish the increment. The
human works on the specification opened by `/dev43:open`, never on
the patch's diff.

So `docs_future/` serves two uses: a stash of an increment in
progress, and a big change specified first, cut into increments, then
run by `dev43:supervise` (~8 h of supervised work so far, good results
with some guidance).

## 6. Weight of the process for the agent — compliance fine, skills to restructure

The suspicion was that ~4,800 lines of skills, trailers and gate rules
cost the agent its fidelity. Measured, they do not: every agent commit
carries its state trailers (the only commit without is a manual fix by
the human), phases commit cleanly, and supervised work goes well.

The remaining issue is the skills themselves, a large text with no
checker. Applying Dev43 to itself does not fit: there is no
specification of Dev43 more abstract than its skills, and the only
test is running projects; a process designed in theory did not
behave so with agents. Contradictions were few in v4, found by
supervising the agent on a project. Refining it is steady work,
several weeks for one person, with continuous progress.

Planned once the v5 form is settled:

- `core` holds only how to read the specification, not how to write
  it.
- The Specification skill is split by document. Each part gives the
  logic of its document and the constraints to respect, not a full
  recipe; the agent is free within them, so it adapts to new
  situations.
- The v5 specification rules are pruned.

Observations for that work, from the beta.8 Specification skill
(1,718 lines):

- About 80% of it is the per-document sections, which already split
  cleanly: operations ~240 lines, ui ~250, technical ~190, security
  ~170, outbound ~150, migrations ~130, api ~110, model ~70.
- A large share of each section is templates and worked examples in
  code blocks. With constraints and logic as the rule, examples can
  move to `docs/examples/` or `patterns.md`, loaded on need.
- A pruning criterion: a constraint `check.py` enforces needs only one
  terse line, since the agent learns the rest from the error message;
  the prose goes to what only judgment can check (silver rule,
  closure, meaning).
- Loading per document saves context on small increments only: a
  feature increment such as members-registering touched ten
  documents. The main gain is that the skills are easier to read and
  maintain.
- Freedom within constraints puts more weight on `check.py`, which
  keeps the forms alike across projects and agents.

## Proposal: a fresh agent for the Implementation

Today the agent that writes the tests may go on to write the code in
the same context; Dev43 does not forbid it. A fresh agent should start
the Implementation, after the Tests' exit commit, with only the
specification, the tests and the commit history.

- It completes the diversity argument above: tests and code check each
  other only if their authors fail independently. In one context, the
  implementer knows how the test writer read the specification, and
  writes code that fits that reading, not the specification.
- It tests the artifacts themselves: if the specification and the
  tests are not enough to implement, they are not closed. A test the
  fresh agent cannot make sense of is a mark, and a finding about the
  Tests phase.
- It costs little: the state is in the trailers, the reasons in the
  commit bodies, the intent in the specification. Restarting from them
  is what the process is designed for.
- `dev43:supervise` already runs one sub-agent per increment; this
  makes it one per phase for Tests and Implementation, supervised or
  not.
- The same reasoning applies one step earlier: a fresh agent for the
  Tests, with only the specification and the plan, checks that the
  specification is closed. Less pressing, since the human reviews the
  specification.

## Verdict

**The premise holds**: agents have no lasting mental model of the
software, and a human who delegates code and tests stops thinking
about the problem. A specification the human owns gives the agent the
context and intent in every session, and keeps the human's thinking
where it is cheap: in Exploration, before anything is written.

What this project confirms:

- The rigour of safety-critical processes was costly because humans
  paid for it; agents pay for most of it now. After the specification
  commit, tests and code took 12 to 28 minutes per feature
  (accounts, create-association, members-registering). The cost left
  is human attention on the specification, which is the point.
- The spec is closed and precise; the threat model with explicit
  rulings, the decision record in commit bodies and checked
  traceability are the strongest parts.
- The agent follows the process faithfully; `docs_future/` and
  supervision work.

What to watch, in order:

1. Readability of the specification is the load-bearing quality:
   ownership lasts only while the human reads it easily. UI factoring
   (section 2) and definitions by properties (section 3) both serve
   it.
2. Below the spec, tests and code check each other, and their
   failures differ, so plain bugs are rare. What escapes is a case
   no artifact considered, mostly concurrency and partial failure
   (see the retrospective). The final human try of the software is
   the backstop; the test metrics (section 4) give a trend.
3. Forward-only, with returns, fits work where the intent can be
   stated first. Where it is found by trying (look, flows), the
   increments must stay small so that the try comes soon.
4. The skills: prune and split them once the v5 form settles
   (section 6).

## Retrospective: a software engineering view

**Old ideas, new economics.** Almost nothing in Dev43 is new alone:
formal specification with invariants and proof obligations (B, Z),
requirements traced to tests (DO-178C, the V-model), tests before code
(TDD), behaviour in structured prose (BDD, Gherkin), decisions recorded
with their reasons (ADRs). Each worked and stayed niche for the same
reason: humans had to write and maintain them, and they drifted from
the code. Agents remove most of that cost: here, 20 to 30 minutes of
tests and code per feature once the specification was committed. What
is new is the combination, and that the specification becomes the only
artifact a human must read: close to the old idea of the specification
as source and the code as its compiled output.

The compiler analogy, and its limit. Nobody reads assembly any
more, because compilers are deterministic and verified. Agents are
neither, so **Dev43 makes the test suite the verifier**. The verifier is
written by an agent, but it is not a single point of failure: the
tests validate the code and the code validates the tests, and writing
a test is a different task from writing code, so their failures
differ. A plain bug needs both to fail the same way. As in N-version
programming, what escapes is what all versions share: a case the
specification, the tests and the code all left out. In gilda, the
surprises were all of that kind and sophisticated: an error while
another user acts at the same time, or the uniqueness of a member's
local name broken by concurrent access in one specific case. The suite
now reaches below the application, into the frameworks: a concurrency
bug in Litestar's sessions, Datastar's behaviour on a network failure.
Few projects are tested that deep.

The residual defects concentrate where the specification abstracts
most: interleaving and partial failure. A lead: a hazard pass, like
the threat model but for these, asking for each invariant kept by a
read then a write, and each operation with a network outcome, what
happens when two runs overlap or one fails midway.

**A V-model at agile speed.** The V-model failed mainly because its
cycles took months, and the requirements were stale before the code
existed. Dev43 runs the whole V in an hour or two per increment, so
forward-only costs little: feedback stays fast. The real constraint is
small increments, which the process enforces.

**What it does not solve, and does not claim to:**

- Requirements engineering stays the hard part. Dev43 makes it
  unavoidable, and moves the hard thinking to the cheapest moment,
  before anything is written.
- Nobody owns the internal quality of the code. The specification
  covers behaviour, security and stack, but no human reads the code's
  structure; it becomes a codebase only agents navigate. That holds
  until a limit is reached (performance, a bug the tests miss) and a
  human must enter code they never shaped. The main long-term risk to
  watch. Likely answers: periodic refactoring increments, and
  constraints on code structure in `technical.md`, checked by the code
  agent check.
- The specification language sits between two worlds: constrained
  English with tags, paths and "When / Otherwise", close to a language
  with a checker but no formal semantics. More formality would bring
  stronger checks and weaker readability. Choosing readability is
  right: readability is what makes ownership possible.

Strength of the evidence. Two projects, one author, greenfield web
apps with one owner: **a credible hypothesis with good early evidence**,
not yet a demonstrated method. Two open questions would test it:

- Teams: several humans owning one specification, merge conflicts in
  `docs/`, product people reviewing a specification they did not
  write.
- Escaped defects: how many problems first appear at the final review
  or in production rather than in the specification. The real metric.

Overall. **The right bet.** Agents made writing code nearly free, so
the scarce and valuable work moves to deciding what the software
should do and checking that it does. Dev43 puts human effort there and
lets agents carry the rest. The remaining risks are no longer about
the process: they are the readability of the specification, the
ownership of the code's internal quality, and transfer to teams.
And the elephant in the room: how does this work on existing software
and brownfield project?
