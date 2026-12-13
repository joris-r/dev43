# API

## General

- [cli] The admin runs commands on the server as `booking <command>`;
  messages go to standard output, errors to standard error.
- [normal] An argument is put in the **normal form** of its type, when
  it has one, before its type is checked.
- [usage] A command with an argument missing or not of its type prints
  its usage, exit code 2.

## Add room

`booking add-room <name> <capacity>`. Runs
/bookings/operations/add-room.

- [duplicate] Prints `A room named <name> exists.`, `<name>` being the
  name given; exit code 1.
- [added] Prints `Added <name>.`; exit code 0.

## Clean up

[nightly] Every day at 03:00 Europe/Paris, with the clock as `now`.
Runs /bookings/operations/clean-up.
