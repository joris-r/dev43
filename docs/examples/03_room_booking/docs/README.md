# Room booking: index

Purpose:
- The staff of one office book its meeting rooms from a web page. A
  booking holds a room for up to 4 hours on one day. Its author gets
  a confirmation email.

Non-goals:
- Recurring bookings.
- Calendar invitations.
- Password reset: a forgotten password means a new account.
- Managing rooms from the web page: the server's admin adds them by
  command line.

Depends on:
- [/accounts](accounts/README.md): users and sessions.
- [/bookings](bookings/README.md): rooms and their bookings.
- [/time](time/README.md): instants and dates, shared by the domains.

Documents:
- [technical.md](technical.md): stack, architecture, tests.
- [security.md](security.md): threat model.
- [performance.md](performance.md): sizes and response times.
- [_ui/](_ui/README.md): the pages of every domain.
- [api-http.md](api-http.md): the calls of the pages.
- [api-cli.md](api-cli.md): the commands of the admin, the nightly job.
- [design.md](design.md): look rules.
- [scenarios.md](scenarios.md): end-to-end scenarios.
