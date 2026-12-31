# contents.md

The communication goal of each text the software shows or sends: a
page, a help, an email, a notice. Whoever writes the text, the agent
or the human, writes it to its goal, and the review checks it against
its goal.

The wording is free; what it claims is not.

## Syntax

### Skeleton

```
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

- The anonymous section is there when needed. Then comes one section per
  text, named after it.
- `Goal:` has one goal per reader.
- There are no tags.

### Citations

The part of an interface a text belongs to cites its section, by path:

- a page, a dialog or a component, by its clause `Text:`, for a text
  without values;
- an element or a send, in its item: `text /contents/<text>`, then the
  values it shows, `showing <values>`. They are under the tag of the item: the
  citation adds none.

### Grammar

The notation is the one of [README.md](README.md#grammar). In `_contents/`,
each section is a file, its title in place of the heading.

```
document    ::= [ constraints ] { text }
text        ::= "## " <name> goal [ constraints ]

goal        ::= "Goal:"        "- " <what a reader learns or does> "."
                               { "- " <the same, for another reader> "." }
constraints ::= "Constraints:" "- " <constraint> "." { "- " <constraint> "." }
```

## Well-formedness

The conditions on every document are in
[README.md](README.md#well-formedness); here are those of the texts.

### [contents]

- There are no tags.
- Each text has `Goal:`, and another document cites it.

## Semantics

### What a goal and a constraint bind

- A goal is a purpose, what the reader learns or does, not a reason.
- A constraint binds the text of its section, one of the anonymous section
  every text. It may be a fixed fact from outside the software, as the human
  gave it, or the source that has it: a contact address, opening hours, a
  legal notice.
- The text itself is elsewhere: written by the agent, in the code; or by the
  human, in sources that `technical.md` names, e.g. the pages of a static
  site.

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

### Obligations

- [text-cited] Every text an interface shows or sends, beyond what it states
  exactly, cites a section.
- [text-truth] No goal and no constraint asks for a claim that the
  specification does not state.
- [text-values] No goal and no constraint names a value of the state: the
  interface gives it after `showing`.
- `/specification/placement` also requires:
  - a text that appears exactly, e.g. a label or the subject of an email, is a
    tagged statement of `ui.md` or `outbound.md`;
  - a section is in the domain of the interfaces that cite it, or at the top
    level when a top-level interface does.

### What a test establishes

- Each value after `showing` is in the text, by the test of the item that
  cites it; not the sentence around it.

### What is checked in the code

- [texts] Each text that a change writes or modifies, or that explains a rule
  it changes, [says only what it may](#what-a-text-may-say), and meets the
  constraints that can be decided, e.g. a length, a link, an order. A text the
  human wrote is checked the same way, and reported without changing it.
- The human judges whether the text reaches its goal, and its tone. They get
  the list of the texts to read, where to see each one, and the languages that
  only an agent has checked.

## Advice

- Only the texts whose goal matters have a section: a message that `ui.md`
  gives in full needs none.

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
