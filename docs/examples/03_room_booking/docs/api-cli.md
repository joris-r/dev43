# Room booking: api-cli

Part:
- /common/technical/command

Default inputs:
- `now`: the server's clock when the call arrives.

Format:
- The admin runs commands on the server as `booking <command>`:
  messages to standard output, errors to standard error.
- [normal] An argument goes through the definition `normal-<type>` of
  its type, `<type>` the name of the type, when it has one, before its
  type is checked.

Invalid:
- [usage] When a command has an argument missing or not of its type:
  prints its usage, exit code 2.

## Add room

Call:
- `booking add-room <name> <capacity>`

Runs:
- /bookings/operations/add-room

Answers:
- [duplicate] Prints `A room named <name> exists.`, `<name>` being the
  name given; exit code 1.
- [added] Prints `Added <name>.`; exit code 0.

## Clean up

Trigger:
- [nightly] Every day at 03:00 Europe/Paris, by a systemd timer.

Runs:
- /accounts/operations/clean-up

Answers:
- [cleaned] Exit code 0.
