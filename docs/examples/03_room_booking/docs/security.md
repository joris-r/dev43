# Room booking: security

Assets:
- Accounts: who has one, their passwords, and the sessions that act as
  them.
- Bookings: who holds a room, and when.
- Titles: the titles of bookings, which may name people or projects.
- Emails: the confirmation emails, sent in the name of the office.

Actors:
- Staff: signed in, may try to see or change what is not theirs.
- Outsider: on the office network, without an account.
- Admin: runs the command `booking` on the server.
- Thief: gets a copy of the database.

Trust:
- Admin: every asset.

## Browser to server

Exposes:
- Accounts, Bookings and Titles, for Staff and Outsider: the pages and
  the calls of the API.

Threats:
- [!signed-out] An outsider reads or changes the bookings or their
  titles.
  - Mitigated: every call on the bookings refuses a visitor who is not
    signed in.
    - /bookings/operations/show-day/unauthenticated
    - /bookings/operations/book/unauthenticated
    - /bookings/operations/cancel/unauthenticated
    - /bookings/operations/delete-account/unauthenticated
- [!false-account] Staff or an outsider opens an account under an email
  that is not theirs.
  - Mitigated: only an email with `office-email(email)`.
    - /accounts/operations/sign-up/outside
  - Accepted: the email is not verified, so any office email without an
    account; an outsider then acts as staff, and the colleague finds
    their email taken and asks the admin.
- [!titles] Staff read the titles of others' bookings.
  - Mitigated: others' bookings come as busy slots.
    - /bookings/operations/show-day/day
- [cancel-other] Staff cancel another's booking, by a call outside
  the page.
  - Mitigated: refused, as an unknown booking.
    - /bookings/operations/cancel/not-owner
- [!enumeration] Staff or an outsider learns who has an account.
  - Accepted: Sign up says it, for any email.
- [!guessing] Staff or an outsider guesses the password of an account.
  - Accepted: any account with a weak password, since there is no rate
    limit; only the hash slows each try.
- [!session] Staff or an outsider acts with the session of another, by a
  script in a title or from another site.
  - Mitigated: titles shown as plain text, and the cookie flags.
    - /ui/page-day/text
    - /api-http/general/cookie

## Server to the SMTP relay

Exposes:
- Emails, for Staff: the titles they write.

Threats:
- [!header-injection] Staff alter the headers of an email by a title.
  - Mitigated: a title has no line break.
    - /bookings/model/title/form

## Stored data

Exposes:
- Accounts, Bookings and Titles, for Thief: the database.

Threats:
- [!stolen-database] A thief reads the database.
  - Mitigated: passwords stored as Argon2id hashes.
    - /accounts/operations/sign-up/created
  - Accepted: everything else, the sessions included, usable until they
    expire; and the weak passwords, by offline guesses.
