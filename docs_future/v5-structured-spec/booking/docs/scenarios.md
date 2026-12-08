# Scenarios

## First booking

The admin has added the rooms Atlas, 4 seats, and Borealis, 8 seats.
No user.

- Ana signs up with `ana@example.org`.
- She sees today's grid, empty.
- She goes to the next day, selects Atlas at 10:00, sets the end to
  11:00 and the title "Team sync", and books.
- The grid shows "Team sync" on Atlas from 10:00 to 11:00.
- She receives the confirmation email: Atlas, that date, 10:00 to
  11:00, "Team sync".

## Slot taken

Ana holds Atlas tomorrow from 10:00 to 11:00, "Team sync". Ben is
signed in, his grid of tomorrow opened before Ana booked.

- Ben selects Atlas at 09:30, sets the end to 10:30, and books.
- He is told the slot was just booked.
- He closes the form: Atlas shows "Booked" from 10:00 to 11:00,
  without its title.

## Cancel

Ana holds Atlas tomorrow from 10:00 to 11:00.

- Ana presses "Cancel" on her booking, then "Cancel booking".
- The grid shows Atlas free from 10:00 to 11:00.

## Leaving

Ana holds Atlas tomorrow from 10:00 to 11:00. Ben is signed in.

- Ana deletes her account from the Account page.
- She lands on Sign up.
- Ben's grid of tomorrow shows Atlas free from 10:00 to 11:00.

## Foreign cancel

Abuse scenario of /security/threats/browser-to-server/cancel-other.
Ana holds Atlas tomorrow from 10:00 to 11:00. Mallory, staff, is
signed in.

- Mallory posts a cancel of Ana's booking to the server, outside the
  page.
- The booking stays: Mallory's and Ana's grids show it.
