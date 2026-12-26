# Room booking: security

Assets:
- The passwords.
- The sessions.
- The titles of bookings, which may name people or projects.
- The bookings themselves: who holds a room.

Actors:
- Staff: signed in, may try to see or change what is not theirs.
- Outsider: on the office network, without an account.
- Admin: runs the command `booking` on the server; trusted.
- Thief: gets a copy of the database.

## Browser to server

Exposes:
- The pages and the calls of the API, for staff and outsiders.

Threats:
- [!titles] A user reads the titles of others' bookings.
  - Mitigated: others' bookings come as busy slots.
    - /bookings/operations/show-day/day
- [cancel-other] A user cancels another's booking, by a call outside
  the page.
  - Mitigated: refused, as an unknown booking.
    - /bookings/operations/cancel/not-owner
- [!outsider] An outsider opens an account.
  - Mitigated: only an email with `office-email(email)`.
    - /accounts/operations/sign-up/outside
- [!impersonation] Someone opens an account under a colleague's unused
  office email.
  - Accepted: the email is not verified; the colleague finds it taken
    and asks the admin.
- [!enumeration] Someone learns who has an account.
  - Accepted: Sign up says the email is taken.
- [!guessing] Someone guesses a password online.
  - Accepted: no rate limit; only the hash slows each try.
- [!script] A title runs as script in another's page.
  - Mitigated: titles shown as plain text.
    - /ui/page-day/text
- [!session-theft] A script or another site uses a session.
  - Mitigated: the cookie flags.
    - /api-http/general/cookie

## Server to the SMTP relay

Exposes:
- The headers and the text of the confirmation emails, for staff,
  through the titles they write.

Threats:
- [!header-injection] A title alters the headers of the email.
  - Mitigated: a title has no line break.
    - /bookings/model/title/form

## Stored data

Exposes:
- The database, for a thief.

Threats:
- [!stolen-database] Passwords read from a copy of the database.
  - Mitigated: stored as Argon2id hashes.
    - /accounts/model/password/matches
