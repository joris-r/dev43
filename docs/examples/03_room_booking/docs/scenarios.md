# Scenarios

## First booking

The admin has added the rooms Atlas, 4 seats, and Borealis, 8 seats.
No user.

1. Ana signs up with `ana@example.org`.
2. She sees today's grid, empty.
3. She goes to the next day, selects Atlas at 10:00, sets the end to
   11:00 and the title "Team sync", and books.
4. The grid shows "Team sync" on Atlas from 10:00 to 11:00.
5. She receives the confirmation email: Atlas, that date, 10:00 to
   11:00, "Team sync".

## Slot taken

Ana holds Atlas tomorrow from 10:00 to 11:00, "Team sync". Ben is
signed in, his grid of tomorrow opened before Ana booked.

1. Ben selects Atlas at 09:30, sets the end to 10:30, and books.
2. He is told the slot was just booked.
3. He closes the form: Atlas shows "Booked" from 10:00 to 11:00,
   without its title.

## Cancel

Ana holds Atlas tomorrow from 10:00 to 11:00.

1. Ana presses "Cancel" on her booking, then "Cancel booking".
2. The grid shows Atlas free from 10:00 to 11:00.

## Leaving

Ana holds Atlas tomorrow from 10:00 to 11:00. Ben is signed in.

1. Ana deletes her account from the Account page.
2. She lands on Sign up.
3. Ben's grid of tomorrow shows Atlas free from 10:00 to 11:00.

## Foreign cancel

Plays: /security/threats/browser-to-server/cancel-other.

Ana holds Atlas tomorrow from 10:00 to 11:00. Mallory, staff, is
signed in.

1. Mallory calls the cancel of Ana's booking, outside the page.
2. Mallory gets the answer of an unknown booking.
3. The booking stays: Mallory's and Ana's grids show it.
