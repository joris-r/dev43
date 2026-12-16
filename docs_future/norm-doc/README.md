# Normalised documents

Dev43 4.16: every document of the specification has one structure.
The change is syntactic: a step of `dev43:migrate` rewrites the
documents, and no decision changes.

The example, [example/docs/](example/docs/README.md), is a recipe box
with two domains, written to these rules.

## Problem

Each document has its own skeleton today. Some have fixed sections,
some free ones, some none. Fields are plain-text labels in operations
and ui, `###` in security, and nothing in model. Overview, technical,
contents and design are free text. Gilda and lafab show each variant.

## Document

- One title: `# <domain>: <role>`, derived from the path.
  - The domain is the folder's domain; at the top level, it is the
    software's name.
  - The role is the file name; `index` for a README, `UI` for ui.md.
- The anonymous section, between the title and the first `##`, holds
  what applies to the whole document.
- Every `##` has a free name: one subject being specified (a
  concept, an operation, an element, a boundary, a text, a
  scenario).
- A section, anonymous or not, holds only clauses:
  - a clause is a clause word on its own line, `Cases:`, then a
    list;
  - a clause of one value is still a list: `HTTP:`, then
    `- GET /recipes`;
  - the clause words of each document are fixed, in a fixed order,
    each at most once per section;
  - clause words are in English, whatever the project's language.
- A list is numbered when its order matters, bulleted otherwise.
- `Statements:` is the generic clause, in any section of any
  document: what no fixed clause word fits, tagged or not.
- A nested list stays a nested list: the outcomes of an action, the
  ruling of a threat, an invariant under its field.

## Paths

- A tag of the anonymous section has no section in its path:
  `/operations/origin`, `/recipes/operations/empty`.
- A tag of a `##` keeps its v4 path: `/recipes/operations/add-recipe/empty`.
- A threat: `/security/<boundary>/<tag>`.
- A tag of the anonymous section may not share the slug of a `##` of
  its document.

## Clause words

Per document, in this order: the anonymous section, then a subject.

- README:
  - `Depends on:`: one domain per item, its path linked to its
    README, then its role. The top level depends on every domain: the
    list is the index of the domains.
  - `Documents:`: one document or folder per item, linked, then its
    role.
- overview: `Purpose:`, `Non-goals:`.
- technical:
  - anonymous: `Stack:`, `Conventions:`, `Test levels:`, `Messages:`,
    and `Audit:` when the software is exposed;
  - a subject (a part, a deployment): `Statements:`.
- security:
  - anonymous: `Assets:`; with nothing to defend, one item
    `None: <why>`;
  - a boundary: `Actors:`, `Threats:`. A threat is a tagged item;
    its ruling stays nested: `Mitigated: <how>.` with the paths of the
    statements, `Accepted: <what the attacker still gets>.`
- model, a concept: `Meaning:`, then
  - `Fields:`: `name: type`, its meaning. An invariant on that field
    alone may be nested under it, tagged.
  - `Invariants:`: tagged, each naming its fields; for one on
    several fields or concepts, and allowed for any.
  - `Definitions:`: untagged, the name first:
    `- Favourite: a recipe whose rating has 5 stars.`
  - or, for an enumeration, `Values:` alone after `Meaning:`:
    untagged, numbered when ordered.
  - The state is a concept like the others, its name free.
- operations:
  - anonymous: `Statements:`; `All operations:`, what applies to
    each, before its cases; `Shared rules:`, what some apply in a
    case: `[known] /recipes/operations/known applies.`;
    `Initial state:`.
  - an operation: `Purpose:` (only if unclear), `HTTP:`, `Trigger:`,
    `Extends:`, `Inputs:`, `Cases:`, `Then:`. Every operation has
    `Cases:`; one with no condition has one case,
    `[result] Always: …`.
- ui:
  - anonymous: `Statements:`; `All elements:`, what applies to every
    element.
  - an element: `Route:` (web) or `Command:` (CLI), where it is
    reached and on what condition; `Mockup:`, its file in `_design/`;
    `Reads:`, the operations whose results it shows; `Shows:`;
    `Actions:`.
  - `Shows:` is numbered when its order is the display order,
    bulleted otherwise, each item then stating its place or
    condition. A CLI's output is `Shows:` too.
  - `Actions:`: one tagged item per trigger, the operation it runs and
    its inputs; each outcome's display nested under it, tagged. A CLI
    command runs its operation here.
  - A part with a list of its own is an element of its own, placed by
    the element that shows it.
- contents:
  - anonymous: `Statements:`; `Constraints:`, shared by all texts.
  - a text: `Goal:`; then, each when needed, `Structure:` (numbered,
    reading order), `Constraints:` (exact texts, required links),
    `Example:` (illustrates, does not bind; a full text is a code
    block inside an item).
  - A text names nothing that uses it: the element or the case that
    uses it cites it.
- design: `Statements:` only; the rules of the look as a whole in the
  anonymous section, those of one element under a `##` of its name in
  ui.md.
- scenarios: `Threat:` (an abuse scenario only), `Start:` (one fact
  per item, who acts included), `Steps:` (numbered).

## Migration

A step of `dev43:migrate`, `To 4.16`. It changes the form only; a
choice it cannot make from the text is marked.

- Each title becomes `# <domain>: <role>`.
- Prose becomes clauses: a v4 label becomes its clause word, a
  one-line binding a one-item list, other prose `Statements:`.
  French clause words are translated.
- README: `Depends on:` split into linked items; the index into
  `Documents:` and `Depends on:`.
- overview: the paragraph becomes `Purpose:`; `## Non-goals` a clause.
- technical: the topics the rules read go to their clauses, the rest
  into `##` subjects.
- security: `## Assets` becomes the clause; each boundary a `##` with
  its actors and its threats.
- model: v4 meaning, fields and definitions into their clauses;
  nested invariants stay; an enumeration becomes `Values:`, and its
  tag and the citations of the tag go.
- operations: `## General` and `## Initial state` into the anonymous
  section; an operation without `Cases:` gets one `Always:` case.
- ui: `## General` into the anonymous section; `At` becomes `Route:`;
  a CLI's `runs` moves into `Actions:`, `Prints:` becomes `Shows:`;
  `Shows, top to bottom:` becomes a numbered `Shows:`; a labelled part
  becomes its own element.
- contents: `Goal`, the structure and the constraints into their
  clauses; `Sent by …` goes.
- design: each rule of one element moves under its `##`.
- scenarios: `Plays <path>.` becomes `Threat:`; the starting state
  `Start:`; the steps are numbered.
- Paths: the citations of `general/`, `initial-state/`, the threats,
  the ui `General` and the parts made elements are rewritten, in the
  documents and in the tests.

## Outline

1. The rules: the Layout of `dev43:specification`, its reference
   specifications [cli.md](../../skills/specification/cli.md) and
   [web.md](../../skills/specification/web.md), and the rules of
   `dev43:core` on paths.
2. `check.py` and its tests:
   - the title matches the path;
   - a section holds only clauses, of its document's words, in order,
     each once; a line outside a list is a clause word;
   - every operation has `Cases:`;
   - a design `##` names an element of ui.md;
   - a tag of the anonymous section shares no slug with a `##`;
   - `Depends on:`, `Extends:` and `Trigger:` read as lists;
   - `General` and `Initial state` no longer special.
3. The other skills that name a v4 form: `dev43:soundness`,
   `dev43:tests`, `dev43:migrate` (earlier steps keep their form).
4. The migration step `To 4.16`.
5. [docs/examples/](../../docs/examples/) rewritten to the rules.
6. Release 4.16.0.

## Open

- `All elements:` overlaps a tagged `Statements:` in the anonymous
  section of ui; `All operations:` keeps a meaning of its own (before
  the cases).

## Next

1. Settle the open point.
2. Carry out the outline, from increment 1.
