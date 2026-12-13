# Dialog Booking

Given `room: /bookings/model/room` and
`start: /time/model/instant`.

- [room] The room's name.
- [start] Choice of the quarter hours of the day not started;
  initially `start`.
- [end] Choice of the quarter hours after [start], up to 4 hours after
  it and up to 20:00; initially one hour after `start`, or 20:00.
- [title] Title field; initially empty.
- [message] Initially hidden.
- [book] Button "Book".
- [close] Button "Close".

Events:
- [start:change] [end] holds one hour after [start], or 20:00.
- [book:click] Runs /bookings/operations/book.
- [book:booked] Closes.
- [book:unknown-room] [message] shows "This room no longer exists.";
  [book] disabled.
- [!book:invalid] Nothing: [start] and [end] offer only valid slots.
- [book:past] [message] shows "This slot has started. Choose
  another."
- [book:taken] [message] shows "This slot was just booked. Choose
  another."
- [close:click] Closes.
