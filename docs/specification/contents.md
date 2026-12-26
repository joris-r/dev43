# contents.md

The communication goal of each text the software shows or sends: a
page, a help, an email, a notice. Whoever writes the text, the agent
or the human, writes it to its goal, and the review checks it against
its goal.

The wording is free; what it claims is not. The [grammar](#grammar) gives
the form, the [semantics](#semantics) what a text may say and who checks
it.

## Skeleton

```
# <domain>: contents

Constraints:
- <A constraint every text meets, e.g. a tone, the one contact
  address.>

## <Text>

Goal:
- <What its reader learns or does.>

Constraints:
- <A constraint on its text, e.g. an order, a length, a fixed fact it
  gives.>
```

## Sections

- The anonymous section, when needed, holds `Constraints:`: those
  every text meets.
- Then one section per text, named after it.
- A section starts with `Goal:`, the communication goal of the text:
  what its reader learns or does, one goal per reader.
- `Constraints:` follows, when needed.
- No tags.

## What it holds

- Goals and constraints, in plain words. A goal is a purpose, not a
  reason.
- The fixed facts from outside the software, as the human gave them, or the
  source that has them: a contact address, opening hours, a legal notice.
- The text itself is written elsewhere: by the agent, in the code;
  or by the human, in sources `technical.md` names, e.g. the pages of
  a static site.
- The values it shows are in the interface.
- A text that appears exactly, e.g. a label or the subject of an
  email, is a tagged statement of `ui.md` or `outbound.md`, and
  tested.
- By the silver rule, only the texts whose goal the human cares
  about: a message `ui.md` gives in full needs no section.

## Citations

- The part of an interface a text belongs to cites its section, by path:
  - a page, a dialog or a component, by its clause `Text:`, for a text
    without values;
  - an element or a send, in its item: `text /contents/<text>`, then the
    values it shows, `showing <values>`.
- A citation of a text adds no tag: the values are under the tag of the
  item.
- Every section is cited.

A booking web application:

```
# Booking: contents

Constraints:
- Informal, with no technical terms.
- The only contact given is `help@example.org`.

## Welcome email

Goal:
- The new member knows their account is ready, and makes a first
  booking.

Constraints:
- It gives the link to the booking page.
- At most five short lines.

## Page Help

Goal:
- The member understands how a booking is confirmed and cancelled.
- The manager knows how to open a slot.
```

The send that carries the first one, in `outbound.md`:

```
Request:
- [message] Email to `<account>`'s email, text /contents/welcome-email,
  showing `<account>`'s name.
```

## Grammar

The notation is the one of [README.md](README.md#grammar). In `_contents/`,
each section is a file, its title in place of the heading.

```
document    ::= [ constraints ] { text }
text        ::= "## " <name> goal [ constraints ]

goal        ::= "Goal:"        "- " <what a reader learns or does> "."
                               { "- " <the same, for another reader> "." }
constraints ::= "Constraints:" "- " <constraint> "." { "- " <constraint> "." }
```

## Semantics

### What a text may say

- **On the software:** only what the specification says. A rule, a delay, a
  promise or a capability that it does not state is false until it does: the
  text needs a statement, which goes to the human.
- **On the outside:** only the facts of `Constraints:`, or of the source it
  names. None is made up.
- **Values:** those the interface gives after `showing`, and no other. A
  link that depends on a value is one; a fixed link is a constraint.
- **The rest is free:** the words, the order, the examples, the politeness,
  within the constraints.

In several languages, each version meets the same goal and the same
constraints, and claims the same.

### Who checks it

- **A test:** each value of `showing` is in the text; not the sentence
  around it.
- **An agent,** at Implementation, on each text the increment adds or
  changes, and on each that explains a rule it changes: what the text
  claims, that it shows no other value, and the constraints that can be
  decided, e.g. a length, a link, an order. It checks a text the human wrote
  the same way, and reports without changing it.
- **The human,** at the final review: whether the text reaches its goal, and
  its tone. They get the list of the texts to read, where to see each one,
  and the languages only the agent has checked.

### Obligations

- **Text:** every text an interface shows or sends, beyond what it states
  exactly, cites a section.
- **Truth:** a goal or a constraint asks for no claim that the
  specification does not state.
- **Values:** no goal and no constraint names a value of the state: the
  interface has it under `showing`.

## Where it lives

- In the domain of the interfaces that cite it, or at the top level
  when a top-level interface does.
- A large one may be a folder, `_contents/`, as
  [a folder of one kind](README.md#folders-of-one-kind) says:
  `/contents/welcome-email` for `_contents/welcome-email.md`.
