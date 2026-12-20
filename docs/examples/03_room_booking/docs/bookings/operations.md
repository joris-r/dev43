# Bookings: operations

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

Extends:
- /accounts/operations/signed-in-request

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`
- `date: /time/model/date`

Definitions:
- [of-day] `of-day(bookings: set of /bookings/model/booking, date: /time/model/date): set of /bookings/model/booking`:
  each `<booking>` of `bookings` such that `date-of(<booking>.start)`
  is `date`.

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [day] Otherwise:
   - Result:
     - `rooms: list of /bookings/model/room`, every room, by name;
     - `own: list of /bookings/model/booking`, those of
       `of-day(bookings.bookings, date)` whose user is
       `visitor.session.user`, by start;
     - `busy: list of /bookings/model/busy-slot`, the others of
       `of-day(bookings.bookings, date)`, by start.

## Book

Extends:
- /accounts/operations/signed-in-request

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`
- `room: /bookings/model/room`
- `start: /time/model/instant`
- `end: /time/model/instant`
- `title: /bookings/model/title`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown-room] When `room` names no room.
3. [invalid] When not `valid-slot(start, end)`.
4. [past] When `start` is before `now`.
5. [taken] When a booking `<booking>` of the room has
   `overlap(<booking>.start, <booking>.end, start, end)`.
6. [booked] Otherwise:
   - Effect: a new booking `<booking>` of the room, for
     `visitor.session.user`, from `start` to `end`, with `title`.
   - Result: `booking: /bookings/model/booking`, `<booking>`.

## Cancel

Extends:
- /accounts/operations/signed-in-request

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`
- `booking: /bookings/model/booking`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [unknown] When `booking` names no booking.
3. [not-owner] When `booking.user` is not `visitor.session.user`.
4. [started] When the booking starts before `now`.
5. [cancelled] Otherwise:
   - Effect: the booking is deleted.

## Delete account

Extends:
- /accounts/operations/delete-account

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [deleted] /accounts/operations/delete-account/deleted applies, and:
   - Effect: the bookings of `visitor.session.user` are
     deleted.

## Clean up

Extends:
- /accounts/operations/clean-up

Inputs:
- `now: /time/model/instant`

Cases:
- [cleaned] /accounts/operations/clean-up/cleaned applies, and:
  - Effect: every booking ending 90 days or more before `now` is
    deleted.
