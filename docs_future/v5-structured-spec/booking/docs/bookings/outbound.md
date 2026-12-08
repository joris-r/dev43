# Outbound

## Booking confirmation

For /bookings/operations/book/booked.

- [mail] An email to the user's email, from `rooms@example.org`,
  through the office SMTP relay, with the text
  /bookings/contents/booking-confirmation.
- [failure] A failure is logged; the booking stays, and the email is
  lost.
