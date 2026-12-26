# Script checks

What `check.py spec` checks on `docs/`, and on it with the patches of
each feature. The agent does not read this list: the script says what is
wrong when it runs. It is here for whoever changes the form or the
script.

- [paths] Every path a document cites resolves, and none is defined
  twice; `docs/` cites nothing in `docs_future/`; several tags share
  a line only in an interface.
- [form] Every document follows the form: its title
  `# <domain>: <role>`, from its path, the top level under one name;
  in each section, only clauses of its document's words, in their
  order, each once and followed by a list; `_design/` is not read;
  no `###`, no table, no `##` named `General`; a document with only
  its anonymous section has no `##`; every operation has `Cases:`; a
  file of a folder of one kind is one section, with no `##`; a kind
  is a file or a folder, never both; no domain has the name of a
  document, e.g. `model` or `api-worker`.
- [names] A type or operation has the same section name in every
  document.
- [overlap] Every patch of a feature applies to `docs/` with the
  patches before it. [paths], [form], [names], [depends], [model],
  [definitions], [operations], [interfaces], [documents],
  [technical], [security], [scenarios], [performance],
  [migrations] and [local-names] also run
  on `docs/` after each patch,
  and report what the patch brings.
- [depends] A domain cites only itself and the domains it declares,
  and the top-level `technical.md`, never another document of the top
  level; the top level cites any domain, but its `technical.md` none;
  dependencies have no cycle; each `Refines` path is an
  operation of a declared domain; an operation cites no interface.
  The script also lists, for each changed operation, its dependent
  domains and its refinements: they are the input of [soundness].
- [operations] In `operations.md`, each operation has `Cases:`:
  one unnumbered case, or numbered cases; `Otherwise` is only the last
  of numbered cases; a guard on the case's line ends with `:` when items
  follow, `.` otherwise; a numbered case without one starts with
  `- When all of:` or `- When any of:`; an effect or a result is never
  on the line of a guard. A refinement has the name of the operation it
  refines, names its inputs and lists its cases in order, with their
  tags; it adds no case, input or result; `applies, and:` is never on
  an `unspecified` case. An `unspecified` case
  has no `Effect:` or `Result:`, and only in partial mode: the last
  `Dev43-Specification` trailer is `partial`.
- [model] In `model.md`, a tag is in an `Invariants:` or
  `Definitions:` clause; each invariant has a tag; a
  section has its shape, one of `Fields:`, `Entity:`, `One of:` or
  `Subset of:`; each field, variant and `Subset of:` type is written as
  the grammar of [model.md](model.md#grammar) says; an entity is held
  in a field of the `Fields:` of the state, other than as the key of a
  map; the state is the first section, named after its domain, or
  `State` at the top level; a path used as a type is a section of a
  `model.md`, and cites like any other.
- [definitions] A definition is a tag, then its signature, under the
  same name, unique among its domain and the domains it depends on. A
  call, alone in its backticks, names a definition of these, at the
  top level of any domain, and gives each argument. No name is in
  bold.
- [local-names] A local name, `<word>`, stands in backticks or inside
  the quotes of a displayed text.
- [interfaces] In `ui.md`, `api.md` and `outbound.md`, file or
  folder, an interface runs a refinement by the path of the
  operation it refines.
  - In `ui.md`: a section is `Page <name>`, `Dialog <name>` or
    `Component <name>`; a page has `Route:`; each item of `Rules:` is
    tagged; an event of `Events:`
    says `On <trigger>:` or `On any of:`, and `Does:` follows the
    items of `On any of:`; a trigger ends with an element, `close of`
    a dialog, or is an outcome, `arrival` or `every <duration>`; a
    cited `./<tag>` is an element, `./<event>/<outcome>` an outcome;
    each input of a run has a source: an element, a given value, a
    value of the route, a value its event raises, `Inputs:` of the
    anonymous section or `with`; an outcome runs no operation;
    outcomes follow `Invalid:`, `Outcomes:` or `No answer:`, in this
    order, under an event that runs an operation; an outcome
    of `Invalid:` is tagged with an input of the operation, or says
    `When <condition>:`; `No answer:` holds one
    outcome, and a run whose operation runs on another part has it, its
    own or the anonymous section's; an event runs at most one
    operation; `nothing:` is the one item of an outcome tagged `[!<case>]`; `closes` alone is in a
    dialog, `closes ./<tag>` names a dialog of its section; a value a
    dialog or a component raises is a source of its holder's run; the
    anonymous section may hold `No answer:`; a dialog or a component
    cites no element of a section holding it.
  - In `api.md`: a call has `Call:`, or `Trigger:`, its one item
    tagged, then `Runs:`; without `Runs:`, it has only `Call:` and
    `Answers:`, with one answer; an item of `Invalid:`, also in the
    anonymous section, is tagged and says `When <condition>: <answer>`;
    `Failure:` holds one tagged item, in the anonymous section or in the
    calls, and a call with a fetch under `With:`, or whose operation runs
    on another part, has it.
  - In `outbound.md`: no line runs an operation; `After:` cites cases
    of operations; a call has `Request:`, its one item, and
    `Failure:`, its one item, or for a send, that of the anonymous
    section; `Failure:` and `Delivery:`, one item each, are in the
    anonymous section or in the sends, never in both; `For each:` and
    `Delivery:` are only in a send.
  - The answers of a run are tagged with exactly the cases of its
    operation, cases with the same answer sharing its line, each tag
    its own path; a case the anonymous section answers has no line,
    except in `ui.md`, where a line of its own replaces that answer.
    An outcome of the anonymous section of `ui.md` also resolves under
    each event that runs an operation, `./<event>/<tag>`; only its own
    path needs a test.
- [documents] The top level has `technical.md` and `security.md`. In a
  domain, several interfaces of a kind each have a name of their own.
- [technical] In each `technical.md`, a tag starts with `!`, on an item of
  `Stack:` or `Conventions:`; that of a
  domain has only `Runs on:` and `Conventions:`. The top-level one has `Stack:`, in the
  anonymous section or in every part, `Test levels:`, `Test budget:` and
  `Checks:`, which has a `Full:` item. With parts:
  - there are several, each with `Role:`, and `Architecture:`;
  - an item of `Runs on:` is a part, or an operation of its domain, then
    its parts, each once; each operation has its item or its domain's; a
    refinement and an operation run by an effect run on the same parts as
    the operation they are with;
  - each interface has `Part:`, its one part. Without parts, there is no `Part:`
    and no `Runs on:`.
- [security] In each `security.md`, each asset and actor has a name,
  once; each item of `Trust:` starts with an actor of its domain or of
  those it depends on, any at the top level; a threat is a tagged item of
  `Threats:` in the section of a boundary, with `Mitigated:`, which has a
  path, `Accepted:`, or both; a section with `Exposes:`
  is a boundary, one without it names a boundary of a domain its
  domain depends on, any at the top level; a nested path of a ruling
  cites a statement or a section, never a threat.
- [scenarios] In `scenarios.md`, a scenario has `Steps:`, a numbered
  list; no tags; each path under `Plays:` is a threat with `Mitigated:`,
  tagged without `!`.
- [performance] `performance.md` is at the top level only; only a
  limit of `Response times:` is tagged, and each is; a path it cites is in
  an interface, `ui.md` or `api.md`, and in one limit only.
- [migrations] `migrations.md` is next to a `model.md`; each
  migration has `After:`, then `Earlier:`, then `Cases:`
  in the form of `operations.md`, with no `Inputs:`, `Definitions:`,
  `Refines:` or `Result:`; `After:` cites only migrations, with no
  cycle; in a domain, exactly one migration cites none of its own
  domain.
- [outline] Every patch of a feature is an increment of its outline,
  not done; an increment without a patch names its shape,
  `code-only`, `tests-only` or `fix`, or reads `<Name> done`.
- [open] No feature is open.
- [not-testable] No statement keeps `(not testable)`: a `!` tag marks it.

As a notice, not a finding: [reach] lists the operations no `ui.md`
or `api.md` runs, no `Effect:` line runs and no operation refines.

## Tests

What `check.py tests` checks on the test files: every file with
`test` in its path, verifier included.

- [coverage] Every tag without `!` and every scenario has a test, and
  no test cites a tag with `!`, though a comment may cite its section
  to explain a setup; an `unspecified` case, and the line of
  an interface answering it, have no test; a threat a scenario plays
  is covered by the test of that scenario; every path a test cites
  resolves.
