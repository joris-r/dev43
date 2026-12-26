# Writing contents.md

## Logic

A text is free in its words but not in its purpose. This document gives
the goal of each text the software shows or sends, so that whoever
writes it knows what to reach, and the human can judge the result. The
text itself is in the code, or in sources `technical.md` names.

A text that must appear exactly, e.g. a label or the subject of an email,
is a tagged statement of `ui.md` or `outbound.md` instead.

## Form

```
Constraints:
- <What every text meets, e.g. a tone.>

## <Text>

Goal:
- <What its reader learns or does, one item per kind of reader.>

Constraints:
- <On this text, e.g. an order, a length, a fixed fact it gives.>
```

## Constraints

- No tags.
- A text claims nothing on the software that the specification does not say:
  a goal that needs such a claim lacks a statement, in its document. A fact
  from outside, e.g. a contact address, is a constraint, as the human gave
  it, or names its source.
- The values a text shows are in the interface, `text /contents/<text>,
  showing <values>`, where a test checks them; never here. It shows no
  other. A link that depends on a value is one.
- A message `ui.md` gives in full has no section.
- Every section is cited where its text appears: by the clause `Text:`
  of a page, a dialog or a component, for a text without values; in the
  item of an element or a send otherwise.
- A section is in the domain of the interface that cites it.

## Advice

- Write a section only for a text whose goal the human cares about.
