# Dialog Cancel

Given `booking: /bookings/model/booking`.

## View

1. [question] "Cancel `<title>`, `<room>`, `<start>` to `<end>`?",
   with the booking's title, room name, start and end times.
2. [message] Initially hidden.
3. [confirm] Button "Cancel booking".
4. [keep] Button "Keep".

## Events

- [confirm] On click on ./view/confirm:
  - runs /bookings/operations/cancel with `booking` from `booking`

  Outcomes:
  - [cancelled]
    - closes
  - [unknown]
    - ./view/message shows "This booking no longer exists."
    - ./view/confirm hidden
  - [not-owner]
    - ./view/message shows "This booking no longer exists."
    - ./view/confirm hidden
  - [started]
    - ./view/message shows "This booking has started."
    - ./view/confirm hidden
  - [no-answer]
    - ./view/message shows "The booking cannot be cancelled now. Try again."

- [keep] On click on ./view/keep:
  - closes
