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
- [of-day] The **bookings of the day**: those whose `start` has
  `date` as its **date**.

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [day] Otherwise:
   - Result:
     - `rooms: list of /bookings/model/room`, every room, by name;
     - `own: list of /bookings/model/booking`, the **bookings of the
       day** of the **user**, by start;
     - `busy: list of /bookings/model/busy-slot`, the other
       **bookings of the day**, by start.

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
3. [invalid] When `start` and `end` do not form a **valid slot**.
4. [past] When `start` is before `now`.
5. [taken] When a booking of the room **overlaps** `start` to `end`.
6. [booked] Otherwise:
   - Effect: a new booking `<booking>` of the room, for the **user**,
     from `start` to `end`, with `title`.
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
3. [not-owner] When the booking is not the **user**'s.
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
   - Effect: the **user**'s bookings are deleted.

## Clean up

Extends:
- /accounts/operations/clean-up

Inputs:
- `now: /time/model/instant`

Cases:
- [cleaned] /accounts/operations/clean-up/cleaned applies, and:
  - Effect: every booking ending 90 days or more before `now` is
    deleted.
