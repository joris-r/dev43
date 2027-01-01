# Bookings: operations

Part:
- /common/technical/server

Initial state:
- [empty] No room and no booking.

## Add room

Inputs:
- `name: /bookings/model/room-name`
- `capacity: /bookings/model/capacity`

Cases:
1. [duplicate] When a room has `name`.
2. [added] Otherwise:
   - Effect: a new room `<room>`, with `name` and `capacity`.
   - Result: `room: /bookings/model/room`, `<room>`.

## Show day

Inputs:
- `session: optional /accounts/model/session`
- `now: /common/model/instant`
- `date: /common/model/date`

Definitions:
- [of-day] `of-day(bookings: set of /bookings/model/booking, date: /common/model/date): set of /bookings/model/booking`:
  each `<booking>` of `bookings` such that `date-of(<booking>.start)`
  is `date`.

Cases:
1. [unauthenticated] When not `signed-in(session, now)`.
2. [day] Otherwise:
   - Result:
     - `rooms: list of /bookings/model/room`, every room, by name;
     - `own: list of /bookings/model/booking`, those of
       `of-day(bookings.bookings, date)` whose user is
       `session.user`, by start;
     - `busy: list of /bookings/model/busy-slot`, the others of
       `of-day(bookings.bookings, date)`, by start.

## Book

Inputs:
- `session: optional /accounts/model/session`
- `now: /common/model/instant`
- `room: /bookings/model/room`
- `start: /common/model/instant`
- `end: /common/model/instant`
- `title: /bookings/model/title`

Cases:
1. [unauthenticated] When not `signed-in(session, now)`.
2. [unknown-room] When `room` names no room.
3. [invalid] When not `valid-slot(start, end)`.
4. [held] When a booking `<booking>` of the room has the user of `session`,
   `start` and `end`:
   - Result: `booking: /bookings/model/booking`, `<booking>`.
5. [past] When `start` is before `now`.
6. [taken] When a booking `<booking>` of the room has
   `overlap(<booking>.start, <booking>.end, start, end)`.
7. [booked] Otherwise:
   - Effect: a new booking `<booking>` of the room, for
     `session.user`, from `start` to `end`, with `title`, `email_failed`
     `false`.
   - Result: `booking: /bookings/model/booking`, `<booking>`.

## Record email failure

Inputs:
- `booking: /bookings/model/booking`

Cases:
1. [gone] When `booking` names no booking.
2. [recorded] Otherwise:
   - Effect: `booking.email_failed` is `true`.

## Cancel

Inputs:
- `session: optional /accounts/model/session`
- `now: /common/model/instant`
- `booking: /bookings/model/booking`

Cases:
1. [unauthenticated] When not `signed-in(session, now)`.
2. [unknown] When `booking` names no booking.
3. [not-owner] When `booking.user` is not `session.user`.
4. [started] When the booking starts before `now`.
5. [cancelled] Otherwise:
   - Effect: the booking is deleted.

## Delete account

Refines:
- /accounts/operations/delete-account

Inputs:
- `session: optional /accounts/model/session`
- `now: /common/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/delete-account/unauthenticated applies.
2. [deleted] /accounts/operations/delete-account/deleted applies, and:
   - Effect: the bookings of `session.user` are
     deleted.

## Clean up

Refines:
- /accounts/operations/clean-up

Inputs:
- `now: /common/model/instant`

Cases:
- [cleaned] /accounts/operations/clean-up/cleaned applies, and:
  - Effect: every booking ending 90 days or more before `now` is
    deleted.
