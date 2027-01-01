# Writing, verifying and validating

How the three artifacts, the specification, the tests and the code, are
written, verified and validated, whatever the language of the specification.
What depends on its form is in
[the specification language](../specification/README.md): the documents and their
clauses, and how each kind of statement is verified and tested.

Taken as given, besides those of the process and the moves:

- a **statement**: a part of the specification that says one thing of the
  software, named by its **path**;
- a **behavior**: what can be observed of the software: a change of its
  state, an answer, a display, a refusal, a call to another software.

The Review of an artifact is its verification, against the rules, then its
validation, against the intent. Each check has a name in brackets, e.g.
[faithful], as in the skills. They are given in their order: what one finds is
fixed before the next. The agent checks of an artifact are made together,
though some verify and others validate. The reviewer judges by reading and
writes no code; the move "Report the findings of an agent check" says how one
goes.

## The three artifacts

- The specification comes from the needs of the human, the tests from the
  specification, the code from the specification and the tests. When two
  disagree, the first in this order wins; if it is the one that is wrong, the
  work returns to it.
- A statement is written once, in the specification. The tests and the code
  cite its path, and never copy its text.
- A doubt is marked once, on the first artifact it concerns. The ruling holds
  for the later ones.
- Marked content is written as if it were accepted: it reads correctly once
  the mark is removed.

What the specification does not say is one of three things:

- **A behavior nobody wrote**: the software does not have it. A change of the
  state, an answer, a display, a refusal or a call that no statement gives is
  a defect, even a useful one, e.g. an account locked after 5 failed logins.
  If it is needed, a statement is missing: a late point.
- **A detail of a behavior that is written**, e.g. the order of a list that
  gives none: it is free, with a mark when the human would care.
- **How the software is built**: it is free when easy to undo; costly to undo,
  it goes to the human.

Two things are no added behavior:

- what the platform does by itself, e.g. a 404 on an unknown address. An agent
  that thinks it matters asks the human, e.g. an error page in English in a
  French application;
- a protection against a common flaw of the stack, e.g. escaping what a page
  shows, as long as no one using the software as specified sees it.

## The specification

### Writing it

Tests and code are derived from it by agents who cannot ask: what it does
not say is lost, and what it says binds them. So it is:

- **closed**: everything it uses is declared, and every situation it opens
  has its outcome;
- **minimal**: a line stays only if the specification would be open without
  it, or if the human would care about another choice (the silver rule). A
  value left free is said to be free;
- **observable**: a behavior is stated as an outcome that a test can observe.
  The steps of a computation are stated only when the human would object to a
  result; otherwise, its properties are;
- **said once**: each statement has one place, and is cited elsewhere;
- **without reasons**: they go to the commit body. An example is there only
  for a statement ambiguous without it.

A change rewrites the passages it touches, so that they read as one
document. A statement that is reworded keeps its path, as tests cite it.

The human decides the risks of security. The agent brings the expertise, and
states each risk in plain words.

When a point needs evidence, or the human wants to see something first, a
throwaway preview is built outside the repository, and deleted at the end of
Exploration.

### Verifying the specification

1. The script: the form, and the patches of every feature.
2. The specifier reads the change again, a self-check before the review:
   - [closed] everything used is declared, every behavior asked for is there;
   - [silver] every line passes the test of **minimal**, above;
   - [duplicate] nothing is stated twice, or follows from another line;
   - [examples] every example is needed;
   - [why] no line gives a reason.

   The specification language adds those of its form.
3. [soundness] An agent check: the statements hold together, and none is
   vague. What it has to establish depends on the language.

### Validating the specification

The human, at a gate, or else at the final review, reads the change against
their needs. They rule on the marks, and judge its size: one too large is
narrowed, or written ahead.

### Specifying existing code

The code shows what the software does, not what was intended. So the
specification of a zone of existing code is not drafted from it:

1. The human and the agent agree on the zone. The agent lists its entry
   points from the code, and helps with questions.
2. The human states claims about the zone: what it should do.
3. The agent looks for counterexamples in the code and the tests. The human
   rules on each:
   - a bug: an entry of the backlog, to fix it;
   - an exception: specified, or left `unspecified`;
   - a wrong claim: corrected.
4. The agent points out the behavior that no claim covers, when the human
   would likely care.

While the coverage is partial:

- a zone not specified, or a case left `unspecified`, keeps its existing
  behavior, and no test cites it;
- new behavior is always specified;
- an existing behavior changes only once its zone is specified.

## The tests

### Writing them

- Each test cites the paths it checks. A path that only explains a setup is
  cited at the level of its section, since citing a statement says that the
  test checks it.
- Every statement of behavior the change adds or changes has a test, unless
  the human accepted it as not testable.
- A test puts the software in a state where the statement applies, and checks
  all that it says, and nothing more: what is left free is not checked.
- The specification gives the cases; the tester chooses the
  values that exercise them, edges included.
- A test reaches its starting state as a user of the software would, from its
  initial state. Data is written directly only when no use of the software
  gives that state, e.g. data of an earlier version.
- The project declares its test levels, e.g. unit and end-to-end, and the
  time each suite may take, its budget. A statement is tested at the
  cheapest level that can observe it; a test at a higher level checks only
  what the lower one cannot observe.
- The existing tests of what the change modifies or removes are updated or
  deleted. They are found by the paths they cite, and by the entry points and
  the displayed texts that change.
- The only other code written is the minimum the tests need to compile, e.g.
  signatures. In a project without code, the test tooling is set up too.

### Seeing them fail

Before the code is written, each new test is run and seen failing for the
right reason: the behavior is missing. A syntax or setup error is fixed.

A new test that already passes is either a negative check, or the check of a
behavior the software already has. It is listed with the reason why it
passes, for the agent check and the commit body. Any other is vacuous, e.g. a
loop over elements that do not exist yet, and is written again.

In an increment without Implementation, every new test passes on the current
code. One that fails shows a counterexample, on which the human rules. If it
is a bug, its test is deleted, the statement leaves the change if the change
added it, and the fix is proposed as an entry of the backlog.

### Verifying the tests

1. The script: every statement has a test, and every path cited exists.
2. The run: the new tests fail for the right reason, or are listed as already
   passing. Without Implementation: all the tests pass, within their budget.
3. The agent checks, on the tests added or changed:
   - [level] each adds something to the tests of the same statement at a
     lower level;
   - [passing] each new test that already passes has a valid reason;
   - [failing] each test that fails would pass with the code the
     specification asks for, on every assertion, those after the first
     failure included.

### Validating the tests

The agent checks, on the tests added or changed, against the specification:

- [faithful] each checks what its statement says, and nothing left free;
- [cases] together, the tests of a statement cover all that it says.

## The code

### Writing it

- The code is written until all the tests pass, disputed ones excepted: they
  tell the agent when it is done. While
  working, only the tests of the paths the increment touches are run; the
  whole suite runs once, before Review.
- It implements each statement in general, beyond the values of its tests.
- The tests written in a Tests phase stay as they are: one that seems wrong
  is [disputed](#disputed-tests). In an increment without a Tests phase, a
  test may be edited when what it checks stays the same, e.g. a moved import,
  with a mark.
- A dependency, a service or an interface that the specification does not
  name has a mark. A routine library of the stack, easy to undo, is only
  listed for the reviewer.
- A doubt on the meaning of the specification that the tests do not settle is
  an opening in it: an amendment or a return.
- A path is cited in the code only where it explains what the reader would
  not see otherwise.

### Disputed tests

A test that seems wrong keeps its content and gets a mark, and the work goes
on. The agent check rules on it:

- the test is right: the code is fixed;
- the test is wrong: a return to Tests;
- the test is faithful to a wrong decision: it goes to the human, for a
  return to Specification.

### Verifying the code

1. The run: every test passes, disputed ones excepted.
   - [budget] Each suite stays within its budget. One over it is made faster,
     or the human is asked to raise the budget.
2. The tests are unchanged since their phase, but for the marks; without a
   Tests phase, only the marked edits are there.
3. The agent checks, on the code the increment changed:
   - [technical] it follows the technical decisions of the specification;
   - [choices] each dependency, service or interface the specification does
     not name is marked, or is a routine library;
   - [security] each entry point, asset or dependency it adds is covered by
     the threat model; and, knowing from it what to protect and from whom,
     the code has none of the common flaws of its stack, e.g. an injection,
     or a secret in the logs.

### Validating the code

The agent checks, on the code the increment changed, against the
specification:

- [general] each statement is implemented for every situation it covers;
- [added] no behavior is there that no statement gives.

The specification language adds those of its documents, e.g. the look of the
software against its mockups. The human validates the software itself, at the
final review.
