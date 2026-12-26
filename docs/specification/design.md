# design.md

The look: the mockups of `ui.md`, and the look rules they cannot
show. Both are checked by eye.

## Skeleton

`design.md`, without mockups:

```
# <domain>: design

Statements:
- <A look rule the mockups cannot show, e.g. a font, a change with
  the screen width, an animation.>
```

`_design/`, with mockups:

```
_design/
  general.md        the look rules, titled # <domain>: general
  <section>.html    one mockup per section of ui.md with a look of its own
  ...               the files the mockups share, e.g. a style sheet, sample images
```

## Mockups

- One mockup per section of `ui.md` with a look of its own: a page,
  a dialog or a component. It is named after its section's slug:
  `_design/page-day.html` for Page Day. With several UIs, those of each
  are in a folder of its name: `_design/ui-admin/page-day.html`.
- It is drawn from its section: it shows the elements of the
  section, and nothing the section lacks.
- One titled frame per variant: each state of the section, each
  screen width its look changes at. Every frame has real content.
- A component's mockup shows each of its variants; a page's mockup
  shows each component once, in place, in one variant.
- The format is the project's, e.g. static HTML pages sharing a
  style sheet.

## Look rules

- Only what the mockups cannot show: what changes between and beyond
  the frames, e.g. with the screen width, an animation; and what
  holds for every page, e.g. the fonts, a punctuation.
- A rule the mockups show is left to them.
- Under `Statements:` of the anonymous section, untagged.

## Where it lives

- `design.md` or `_design/`, never both: `design.md` holds the look
  rules alone; `_design/` takes its place once there is a mockup,
  its `general.md` holding the look rules.
- Next to the `ui.md` it is drawn from, usually at the top level.

## Coverage

- No test cites the design: the human checks the look by eye at
  review.
- The soundness check confirms that each mockup shows every element
  and variant of its section, and nothing more.

The look rules of a website designed for phones first:

```
# Photos: general

Statements:
- Designed first for a phone; on a wider screen, the text column
  grows up to 40 rem.
- The visitor's system font, with no downloaded font.
- A photo on its own page is shown whole; in a list, it is cropped
  to a 3:2 thumbnail.
- The slideshow fades from one photo to the next every 1.5 s; when
  the visitor asks for less motion, it changes without fading.
```
