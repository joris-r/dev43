# design.md

The look: the mockups of `ui.md`, and the look rules they cannot
show. Both are checked by eye.

The behavior is in `ui.md`; the design only gives it a look. The
[grammar](#grammar) gives the form, the [semantics](#semantics) what a
mockup binds and who compares the software with it.

## Skeleton

`design.md`, without mockups:

```
# <domain>: design

Look:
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
- A component's mockup shows each of its looks; a page's mockup
  shows each component once, in place, in one look.
- The format is the project's, e.g. static HTML pages sharing a
  style sheet.

## Frames

A mockup is made of titled frames, each with real content:

- one per look an element can take, not per combination: the grid with
  bookings, the grid empty, the message shown, the button disabled. One
  frame may show several, when they can occur together;
- one per screen width where the layout changes, in the most common state
  only;
- one with difficult content, where the layout could suffer from it: a very
  long title, a full day.

## Look rules

- `Look:` holds what the mockups cannot show and an eye judges: what
  changes between and beyond the frames, e.g. with the screen width, an
  animation; and what holds for every page, e.g. the fonts, a punctuation.
  Untagged.
- A rule the mockups show is left to them, so that the two never differ.
- What a test can observe at a reasonable cost is a tagged statement of
  `ui.md`: `[fit] The grid fits a screen 1280 px wide without scrolling
  sideways, up to 8 rooms.`

The look rules of a website designed for phones first:

```
# Photos: general

Look:
- Designed first for a phone; on a wider screen, the text column
  grows up to 40 rem.
- The visitor's system font, with no downloaded font.
- A photo on its own page is shown whole; in a list, it is cropped
  to a 3:2 thumbnail.
- The slideshow fades from one photo to the next every 1.5 s; when
  the visitor asks for less motion, it changes without fading.
```

## Grammar

The notation is the one of [README.md](README.md#grammar). `design.md` and
`_design/general.md` have the same form, but for their title.

```
document    ::= "Look:" "- " <look rule> "." { "- " <look rule> "." }
mockup      ::= frame { frame }
frame       ::= <title> <the section, in one state, at one width>
```

The form of `mockup` is the one of its format.

## Semantics

### What a mockup binds

- **The look:** what an eye sees with the two side by side: the layout, the
  order, the alignments, the relative sizes, the colours, the fonts, what
  stands out. The software looks like the same page.
- **Not the measurements:** a difference no eye sees is none. One that
  matters is a look rule, or a statement of `ui.md`.
- **Not the content:** it is an example. The software shows its own, and
  the layout holds when it is longer, shorter or empty.
- **Not the behavior:** `ui.md` decides it. A mockup that disagrees with it
  is a defect, which goes to the human.

What no frame shows follows from the others, and is left to the agent.

### Who compares

- **An agent,** at Implementation, for each frame the increment affects:
  it puts the software in the state of the frame, takes a screenshot, and
  compares it with the frame and the look rules. A difference an eye sees
  is fixed, or reported with its reason.
- **The human,** at the final review, judges the result. They get the list
  of the pages to look at, and the differences kept.

Without a means to take screenshots in the project, the agent says so, and
the human compares all of it.

### Obligations

- **Elements:** each mockup shows every element of its section, and no
  other.
- **Looks:** each look an element can take is in a frame, and each frame is
  a state its section can be in.
- **Once:** no look rule says what a frame shows, nor what a test can
  observe at a reasonable cost.

## Where it lives

- `design.md` or `_design/`, never both: `design.md` holds the look
  rules alone; `_design/` takes its place once there is a mockup,
  its `general.md` holding the look rules.
- Next to the `ui.md` it is drawn from, usually at the top level.

## Coverage

No test cites the design: it is [compared](#who-compares) by eye.
