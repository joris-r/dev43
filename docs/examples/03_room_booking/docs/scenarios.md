# Room booking: scenarios

## First booking

Start:
- The rooms are Atlas, 4 seats, and Borealis, 8 seats.
- No user.
- Ana is on Sign up.

Steps:
1. Ana signs up with `ana@example.org`.
2. She sees today's grid, empty.
3. She goes to the next day, selects Atlas at 10:00, sets the end to
   11:00 and the title "Team sync", and books.
4. The grid shows "Team sync" on Atlas from 10:00 to 11:00.
5. She receives the confirmation email: Atlas, that date, 10:00 to
   11:00, "Team sync".

## Slot taken

Start:
- Ana and Ben are signed in, each on the grid of tomorrow.
- Atlas is free tomorrow.

Steps:
1. Ana books Atlas from 10:00 to 11:00, "Team sync".
2. Ben, whose grid still shows Atlas free, selects it at 09:30, sets
   the end to 10:30 and the title "Review", and books.
3. He is told the slot was just booked.
4. He closes the form: Atlas shows "Booked" from 10:00 to 11:00,
   without its title.

## Cancel

Start:
- Ana holds Atlas tomorrow from 10:00 to 11:00, its only booking.
- She is on the grid of tomorrow.

Steps:
1. Ana presses "Cancel" on her booking, then "Cancel booking".
2. The grid shows Atlas free from 10:00 to 11:00.

## Leaving

Start:
- Ana holds Atlas tomorrow from 10:00 to 11:00.
- She is on her Account page.
- Ben is on the grid of tomorrow.

Steps:
1. Ana deletes her account.
2. She lands on Sign up.
3. Within a minute, Ben's grid shows Atlas free from 10:00 to 11:00.

## Foreign cancel

Plays:
- /security/browser-to-server/cancel-other

Start:
- Ana holds Atlas tomorrow from 10:00 to 11:00.
- Mallory, Staff, is signed in.

Steps:
1. Mallory calls the cancel of Ana's booking, outside the page.
2. Mallory gets the answer of an unknown booking.
3. Ana opens the grid of tomorrow: her booking is still there.
