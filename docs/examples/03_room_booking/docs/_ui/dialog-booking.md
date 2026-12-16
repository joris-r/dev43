# Dialog Booking

Given `room: /bookings/model/room` and
`start: /time/model/instant`.

## View

1. [room] The room's name.
2. [start] Choice of the quarter hours of the day not started;
   initially `start`.
3. [end] Choice of the quarter hours after ./view/start, up to
   4 hours after it and up to 20:00; initially one hour after
   `start`, or 20:00.
4. [title] Title field; initially empty.
5. [message] Initially hidden.
6. [book] Button "Book".
7. [close] Button "Close".

## Events

- [start] On change of ./view/start:
  - ./view/end shows one hour after ./view/start, or 20:00

- [book] On click on ./view/book:
  - runs /bookings/operations/book

  Outcomes:
  - [invalid-title]
    - ./view/message shows the rule of /bookings/model/title/form
  - [booked]
    - closes
  - [unknown-room]
    - ./view/message shows "This room no longer exists."
    - ./view/book disabled
  - [!invalid]
    - nothing: ./view/start and ./view/end offer only valid slots
  - [past]
    - ./view/message shows "This slot has started. Choose another."
  - [taken]
    - ./view/message shows "This slot was just booked. Choose another."
  - [no-answer]
    - ./view/message shows "The booking cannot be saved now. Try again."

- [close] On click on ./view/close:
  - closes
