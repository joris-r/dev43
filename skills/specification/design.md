# Writing design.md or _design/

## Logic

The look, checked by eye. The mockups are drawn from `ui.md` and show
it; the look rules say only what a still image cannot: what changes with
the screen width, an animation, what holds for every page.

## Form

Without mockups, `design.md`, with its rules under `Statements:`.

Once there is a mockup, `_design/` in its place:

```
_design/
  general.md        the look rules, titled # <domain>: general
  page-day.html     the mockup of Page Day of ui.md
  ...               shared files, e.g. a style sheet, sample images
```

The format of the mockups is the project's, e.g. static HTML sharing a
style sheet.

## Constraints

- One mockup per section of `ui.md` with a look of its own, named by the
  section's slug.
- It shows the elements of its section and nothing more: one titled
  frame per state, and per screen width where the look changes, with
  real content.
- The variants of a component are in its own mockup; a page shows it
  once.
- No tags.
- With several UIs, the mockups of each are in a folder of its name:
  `_design/ui-admin/page-day.html`.
- It is next to the `ui.md` it is drawn from.
