# Room booking: Dialog Cancel

Given:
- `booking: /bookings/model/booking`

View:
1. [question] "Cancel `<title>`, `<room>`, `<start>` to `<end>`?",
   with the booking's title, room name, start and end times.
2. [message] Initially hidden.
3. [confirm] Button "Cancel booking".
4. [keep] Button "Keep".

Events:
- [confirm-click] On click on ./confirm:
  - runs /bookings/operations/cancel with `booking` from `booking`

  Outcomes:
  - [cancelled]
    - closes
  - [unknown]
    - ./message shows "This booking no longer exists."
    - ./confirm hidden
  - [not-owner]
    - ./message shows "This booking no longer exists."
    - ./confirm hidden
  - [started]
    - ./message shows "This booking has started."
    - ./confirm hidden

  No answer:
  - [lost]
    - ./message shows "The booking cannot be cancelled now. Try again."

- [keep-click] On click on ./keep:
  - closes
