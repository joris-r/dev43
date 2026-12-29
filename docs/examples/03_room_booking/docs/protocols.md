# Room booking: protocols

## Book a slot

Goal:
- The server holds one booking of the slot for the user, and the tab shows
  it, once an answer comes.

How:
- /ui/dialog-booking/book-click calls /api-http/book; then the dialog
  closes, and /ui/page-day/show loads the day again.

Breaks:
- [lost-answer] The slot is booked, and the tab cannot know it:
  /ui/dialog-booking/book-click/lost asks for a new try, and the day loads
  again.
- [twice] The new try finds the booking of the first:
  /bookings/operations/book/held, and the dialog closes.
- The new try has another title. Accepted: the booking keeps the first one,
  which the day shows.

## Report a failed email

The email leaves after the answer to the tab, so its failure comes too late
for that answer.

Goal:
- When the relay does not accept the confirmation email of a booking, a tab of
  its user on that day says so in the end, while the booking exists and its
  loads are answered.

How:
1. /bookings/operations/book stores the booking, and the tab is answered;
   then the server sends /bookings/outbound/booking-confirmation.
2. On its failure, /bookings/api/email-failed records it in the booking.
3. /ui/page-day/show loads the day every 60 seconds, and
   /ui/page-day/email-failed shows.

Breaks:
- [cancelled] The booking is cancelled before the failure is known: nothing is
  recorded, by /bookings/operations/record-email-failure/gone.
- The relay accepts the email, and its answer is lost. Accepted: the tab says
  that the email may not have been sent, though it arrives.
- The server stops before the answer of the relay. Accepted: the email may be
  lost, and nothing says so; the day still shows the booking.
- The relay accepts the email, and cannot deliver it. Accepted: the server
  never knows, and nothing says so.
