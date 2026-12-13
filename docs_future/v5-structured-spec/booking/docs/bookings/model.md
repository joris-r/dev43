# Model

## Bookings

- `rooms: set of /bookings/model/room`
- `bookings: set of /bookings/model/booking`

Invariants:
- [room-name] No two rooms have the same name.
- [overlap] No two bookings of the same room **overlap**.

## Room

Entity:
- `name: /bookings/model/room-name`
- `capacity: /bookings/model/capacity`

## Room name

- A `string`.

Invariants:
- [form] 1 to 40 characters, trimmed.

Definitions:
- [normal] The **normal form** of a string: the string trimmed.

## Capacity

The number of seats of a room.

- An `integer`.

Invariants:
- [range] From 1 to 50.

## Booking

A room held by a user for a slot.

Entity:
- `room: /bookings/model/room`
- `user: /accounts/model/user`
- `start: /time/model/instant`
- `end: /time/model/instant`
- `title: /bookings/model/title`

Invariants:
- [slot] `start` and `end` form a **valid slot**.

Definitions:
- [valid] A **valid slot**: a `start` and an `end` such that all of:
  - `start` is before `end`;
  - both fall on a quarter hour;
  - both have the same **date**, from 08:00 to 20:00;
  - `end` is at most 4 hours after `start`.
- [overlaps] Two slots **overlap** when each starts before the other ends.

## Title

What the booking is for.

- A `string`.

Invariants:
- [form] 1 to 80 characters, trimmed, with no line break.

Definitions:
- [normal] The **normal form** of a string: the string trimmed.

## Busy slot

A slot of a room booked by another user, without who or why. Not
stored: a result of /bookings/operations/show-day.

- `room: /bookings/model/room`
- `start: /time/model/instant`
- `end: /time/model/instant`
