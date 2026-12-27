# Shipping quote: api-cli

Part:
- /common/technical/command

Format:
- Counter staff run `ship <command>`; messages go to standard output,
  errors to standard error.
- [normal] An argument goes through the definition `normal-<type>` of
  its type, `<type>` the name of the type, when it has one, before its
  type is checked.

Invalid:
- [usage] When a command has an argument missing or not of its type:
  prints its usage, exit code 2.

## Quote

Call:
- `ship quote letter <country> [--express]`
- `ship quote box <weight> <length>x<width>x<height> <country> [--express]`
- `ship quote tube <weight> <length>x<diameter> <country> [--express]`

Runs:
- /operations/quote

With:
- `service`: `express` with `--express`, `standard` without it.

Answers:
- [too-heavy] Prints `Too heavy: 30 kg at most.`; exit code 1.
- [too-large] Prints `Too large for this service.`; exit code 1.
- [no-express] Prints `No express service for this shipment.`; exit
  code 1.
- [letter] Prints `<price> EUR, <days> days.`; exit code 0.
- [parcel] Prints `<price> EUR, <days> days.`; exit code 0.
