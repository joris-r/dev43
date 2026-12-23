# Shed: technical

Stack:
- Python 3.13, Flask, SQLite.
- One server, with the `shed` command on the same machine.
- The operations run in the server process.
- The reminders go through the SMTP server of the host.

Conventions:
- [!token] A token is 32 random bytes from the system's secure
  source, in hex.

Test levels:
- API: pytest with Flask's test client, on a temporary database, the
  mail service mocked; it observes the answers, the state and the
  emails sent.

Test budget:
- API: at most 1 min.

Checks:
- Full: `pytest`.
