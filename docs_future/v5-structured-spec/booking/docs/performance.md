# Performance

## Sizes

- Users: up to 500.
- Sessions: up to 3 per user.
- Rooms: up to 30.
- Bookings: up to 300 a day, kept 90 days after their end; up to
  40,000.

## Points

- [day] Show day reads the bookings of one date.
  - Met: an index on the start of bookings.
- [overlap] Book looks for an overlapping booking of the room.
  - Met: an index on the room and start of bookings.
- [clean-up] Clean up goes through every session and booking.
  - Accepted: a few seconds at night.
