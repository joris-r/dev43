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
