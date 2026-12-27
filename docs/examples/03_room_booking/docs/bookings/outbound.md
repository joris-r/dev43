# Bookings: outbound

Part:
- /common/technical/server

Default delivery:
- [!stop] An email not yet sent when the software stops is lost.

## Booking confirmation

After:
- /bookings/operations/book/booked

Request:
- [message] Email to the email of `booking`'s user, from
  `rooms@example.org`, through the office SMTP relay, with the
  subject "Booked: <room>, <date>", `<room>` the room's name and
  `<date>` being `date-of(booking.start)`, text
  /bookings/contents/booking-confirmation, showing the room's name,
  `<date>`, `booking`'s start time, end time and title, and a link to the
  Day page of `<date>`.

Answers:
- [sent] The relay accepts it.

Failure:
- [failed] Any other answer, or none within 10 s: logged, then
  dropped; the booking stays.
