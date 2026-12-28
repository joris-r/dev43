# Room booking: Dialog Booking

Given:
- `room: /bookings/model/room`
- `start: /time/model/instant`

View:
1. [room] The room's name.
2. [start] Choice of the quarter hours of the day not started;
   initially `start`.
3. [end] Choice of the quarter hours after ./start, up to
   4 hours after it and up to 20:00; initially one hour after
   `start`, or 20:00.
4. [title] Title field; initially empty.
5. [message] Initially hidden.
6. [book] Button "Book"; disabled while a call of ./book-click waits.
7. [close] Button "Close".

## start-change

On:
- change of ./start

Does:
- ./end shows one hour after ./start, or 20:00

## book-click

On:
- click on ./book

Does:
- calls /api-http/book

Invalid:
- [title]
  - ./message shows the rule of /bookings/model/title/form

Outcomes:
- [booked], [held]
  - closes
- [unknown-room]
  - ./message shows "This room no longer exists."
  - ./book disabled
- [!invalid]
  - nothing: ./start and ./end offer only valid slots
- [past]
  - ./message shows "This slot has started. Choose another."
- [taken]
  - ./message shows "This slot was just booked. Choose another."

No answer:
- [lost]
  - ./message shows "No answer from the server. Try again."

## close-click

On:
- click on ./close

Does:
- closes
