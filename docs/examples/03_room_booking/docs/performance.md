# Performance

## Sizes

- /accounts/model/user: 500, after 5 years.
- /accounts/model/session: 3 per user.
- /bookings/model/room: 30.
- /bookings/model/booking: 300 a day, kept 90 days after their end.

## Response times

Measured on the server, from the request received to the end of its
answer, on 4 cores, at the sizes above.

- [day] /api/show-day: at most 200 ms.
- [clean-up] /api/clean-up: at most 10 s.
- [calls] Every page, and every other call: at most 300 ms.
