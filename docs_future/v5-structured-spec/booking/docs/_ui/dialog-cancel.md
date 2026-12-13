# Dialog Cancel

Given `booking: /bookings/model/booking`.

- [question] "Cancel `<title>`, `<room>`, `<start>` to `<end>`?", with
  the booking's title, room name, start and end times.
- [message] Initially hidden.
- [confirm] Button "Cancel booking".
- [keep] Button "Keep".

Events:
- [confirm:click] Runs /bookings/operations/cancel with:
  - `booking`: `booking`.
- [confirm:cancelled] Closes.
- [confirm:unknown] [message] shows "This booking no longer exists.";
  [confirm] hidden.
- [confirm:not-owner] [message] shows "This booking no longer
  exists."; [confirm] hidden.
- [confirm:started] [message] shows "This booking has started.";
  [confirm] hidden.
- [keep:click] Closes.
