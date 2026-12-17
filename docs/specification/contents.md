# contents.md

The communication goal of each text the software shows or sends: a
page, a help, an email, a notice. Whoever writes the text, the agent
or the human, writes it to its goal, and the review checks it against
its goal.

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
- <A constraint on its text, e.g. a part it gives, an order, a
  length.>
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

- Goals and constraints, in plain words. The wording is free within
  them.
- The text itself is written elsewhere: by the agent, in the code;
  or by the human, in sources `technical.md` names, e.g. the pages of
  a static site.
- A text that appears exactly, e.g. a label or the subject of an
  email, is a tagged statement of `ui.md` or `outbound.md`, and
  tested.
- A goal is a purpose, not a reason.
- By the silver rule, only the texts whose goal the human cares
  about: a message `ui.md` gives in full needs no section.

## Citations

- The part of an interface a text belongs to cites its section, by
  path: a page, a dialog or a component by its clause `Text:`; an
  element or a send in its item, `text /contents/<text>`.
- A citation of a text adds no tag.
- Every section is cited.

## Where it lives

- In the domain of the interfaces that cite it, or at the top level
  when a top-level interface does.
- A large one may be a folder, `_contents/`, as
  [a folder of one kind](README.md#folders-of-one-kind) says:
  `/contents/welcome-email` for `_contents/welcome-email.md`.

## Coverage

- No test cites `contents.md`: the human reads the texts against
  their goals at the final review.
- The soundness check confirms that every text an interface shows or
  sends, beyond what it states exactly, cites a section.

A booking web application:

```
# Booking: contents

Constraints:
- Informal, with no technical terms.
- The only contact given is the support address.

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
