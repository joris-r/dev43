# Model

## Bookings

The state of the domain.

- `rooms: set of /bookings/model/room`
  - [room-id] No two rooms have the same id.
  - [room-name] No two rooms have the same name.
- `bookings: set of /bookings/model/booking`
  - [booking-id] No two bookings have the same id.
  - [overlap] No two bookings of the same room overlap.
  - [owner] The user of each booking is in `users` of
    /accounts/model/accounts.

## Room

- `id: integer`
- `name: /bookings/model/room-name`
- `capacity: /bookings/model/capacity`

## Room name

- [input] Given as input: 1 to 40 characters once trimmed; stored
  trimmed.

## Capacity

The number of seats of a room.

- [input] Given as input: an integer from 1 to 50.

## Booking

A room held by a user for a slot.

- `id: integer`
- `room: /bookings/model/room`
- `user: /accounts/model/user`
- `start: /model/instant`
- `end: /model/instant`
  - [slot] `start` and `end` form a valid slot.
- `title: /bookings/model/title`

Definitions:
- [valid] A valid slot: a `start` and an `end` such that all of:
  - `start` is before `end`;
  - both fall on a quarter hour;
  - both are on the same date, from 08:00 to 20:00;
  - `end` is at most 4 hours after `start`.
- [overlaps] Two slots overlap when each starts before the other ends.

## Title

What the booking is for.

- [input] Given as input: 1 to 80 characters once trimmed, with no
  line break; stored trimmed.

## Busy slot

A slot of a room booked by another user, without who or why. Not
stored: a result of /bookings/operations/show-day.

- `room: /bookings/model/room`
- `start: /model/instant`
- `end: /model/instant`
