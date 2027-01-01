# Common: model

## Common

Stores nothing.

## Instant

A point in time, to the minute, in the time zone Europe/Paris.

Subset of:
- `time`

Invariants:
- [minute] Its seconds are 0.

Definitions:
- [date-of] `date-of(t: /common/model/instant): /common/model/date`: the
  day of `t` in Europe/Paris.

## Date

A day in Europe/Paris.

Subset of:
- `date`

Definitions:
- [normal-date] `normal-date(text: string): optional /common/model/date`:
  the day `text` writes as `YYYY-MM-DD`; none when it writes none.
