# Room booking: performance

Sizes:
- /accounts/model/user: 500, after 5 years.
- /accounts/model/session: 3 per user.
- /bookings/model/room: 30.
- /bookings/model/booking: 300 a day, kept 90 days after their end.

Load:
- /api-http/show-day: 50 tabs, each every minute.

Measured:
- On the server, from the request received to the end of its answer,
  on 4 cores, at the sizes above.

Response times:
- [day] /api-http/show-day: at most 200 ms.
- [clean-up] /api-cli/clean-up: at most 10 s.
- [calls] Every page, and every other call: at most 300 ms.
