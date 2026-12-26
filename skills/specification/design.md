# Writing design.md or _design/

## Logic

The look, checked by eye. The mockups are drawn from `ui.md` and show
it; the look rules say only what a still image cannot: what changes with
the screen width, an animation, what holds for every page.

## Form

Without mockups, `design.md`, with only its look rules, untagged:

```
Look:
- <What the mockups cannot show and an eye judges, e.g. a font.>
```

Once there is a mockup, `_design/` in its place:

```
_design/
  general.md        the look rules, under Look:, titled # <domain>: general
  page-day.html     the mockup of Page Day of ui.md
  ...               shared files, e.g. a style sheet, sample images
```

The format of the mockups is the project's, e.g. static HTML sharing a
style sheet.

## Constraints

- One mockup per section of `ui.md` with a look of its own, named by the
  section's slug.
- It shows the elements of its section and nothing more, in titled frames
  with real content, each a state that can occur. Every look an element can
  take is in a frame, and every width where the layout changes.
- It binds what an eye sees side by side: the layout, the order, the
  relative sizes, the colours, the fonts. Not the exact measurements, nor
  the sample content. On behavior, `ui.md` decides.
- A look rule repeats nothing a mockup shows. What a test can observe at a
  reasonable cost is a tagged statement of `ui.md`, e.g. a grid that fits a
  screen 1280 px wide.
- The looks of a component are in its own mockup; a page shows it
  once.
- No tags.
- With several UIs, the mockups of each are in a folder of its name:
  `_design/ui-admin/page-day.html`.
- It is next to the `ui.md` it is drawn from.

## Advice

- One frame per look, not per combination: a frame may show several looks
  that can occur together.
- Draw another width in the most common state.
- Add a frame with difficult content, e.g. a very long title, where the
  layout could suffer.
