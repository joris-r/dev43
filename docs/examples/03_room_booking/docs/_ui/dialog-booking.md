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
6. [book] Button "Book".
7. [close] Button "Close".

Events:
- [start-change] On change of ./start:
  - ./end shows one hour after ./start, or 20:00

- [book-click] On click on ./book:
  - runs /bookings/operations/book

  Invalid:
  - [title]
    - ./message shows the rule of /bookings/model/title/form

  Outcomes:
  - [booked]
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
    - ./message shows "The booking cannot be saved now. Try again."

- [close-click] On click on ./close:
  - closes
