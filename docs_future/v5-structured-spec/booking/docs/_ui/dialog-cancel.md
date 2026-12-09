# Dialog Cancel

Given `booking: /bookings/model/booking`.

- [question] "Cancel `<title>`, `<room>`, `<start>` to `<end>`?", with
  the booking's title, room name, start and end times.
- [message] By case:
  - after [confirm:unknown] or [confirm:not-owner], "This booking no
    longer exists.";
  - after [confirm:started], "This booking has started."
- [confirm] Button "Cancel booking", until [message] is shown.
  - Runs /bookings/operations/cancel with:
    - `id`: `booking`.
- [keep] Button "Keep": closes; Page Day reloads its data.

Cancel, by case:
- [confirm:cancelled] Closes; Page Day reloads its data.
- [confirm:unknown] [message] shown.
- [confirm:not-owner] [message] shown.
- [confirm:started] [message] shown.
