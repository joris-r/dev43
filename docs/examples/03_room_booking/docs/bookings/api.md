# Bookings: api

Part:
- /common/technical/server

## Email failed

Trigger:
- [failed] On /bookings/outbound/booking-confirmation/failed.

Runs:
- /bookings/operations/record-email-failure

With:
- `booking`: the one the email confirms.

Answers:
- [gone], [recorded] Nothing.
