# Bookings: model

## Bookings

Fields:
- `rooms: set of /bookings/model/room`, in the database.
- `bookings: set of /bookings/model/booking`, in the database.

Invariants:
- [room-name] No two rooms have the same name.
- [no-overlap] No two bookings `<a>` and `<b>` of the same room have
  `overlap(<a>.start, <a>.end, <b>.start, <b>.end)`.

## Room

Entity:
- `name: /bookings/model/room-name`
- `capacity: /bookings/model/capacity`

## Room name

Subset of:
- `string`

Invariants:
- [form] 1 to 40 characters, trimmed.

Definitions:
- [normal-room-name] `normal-room-name(text: string): string`:
  `text` trimmed.

## Capacity

Meaning:
- The number of seats of a room.

Subset of:
- `integer`

Invariants:
- [range] From 1 to 50.

## Booking

Meaning:
- A room held by a user for a slot.

Entity:
- `room: /bookings/model/room`
- `user: /accounts/model/user`
- `start: /time/model/instant`
- `end: /time/model/instant`
- `title: /bookings/model/title`

Invariants:
- [slot] `valid-slot(start, end)`.

Definitions:
- [valid-slot] `valid-slot(start: /time/model/instant, end: /time/model/instant): boolean`:
  all of:
  - `start` is before `end`;
  - both fall on a quarter hour;
  - `date-of(start)` is `date-of(end)`, and both are from 08:00 to
    20:00;
  - `end` is at most 4 hours after `start`.
- [overlap] `overlap(start: /time/model/instant, end: /time/model/instant, other-start: /time/model/instant, other-end: /time/model/instant): boolean`:
  `start` is before `other-end`, and `other-start` before `end`.

## Title

Meaning:
- What the booking is for.

Subset of:
- `string`

Invariants:
- [form] 1 to 80 characters, trimmed, with no line break.

Definitions:
- [normal-title] `normal-title(text: string): string`: `text` trimmed.

## Busy slot

Meaning:
- A slot of a room booked by another user, without who or why.

Fields:
- `room: /bookings/model/room`
- `start: /time/model/instant`
- `end: /time/model/instant`
