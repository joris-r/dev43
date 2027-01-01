# Backlog

## Tooling

1. Run the tests in parallel: 29 s instead of 99 s on 8 cores, measured.

## Specify the existing commands

1. `open`, `save` and `close`: they rewrite the specification folder, and
   must protect the uncommitted work.
2. `integrate` and `render`: the other commands on patches.
3. `tests` and `impacted`: the citations of the tests.
4. `recite`: the citations whose path moves.

## Once the commands are specified

1. Write the threat model.
2. Refuse a Python older than 3.12 with a clear message.
3. Write performance.md: the sizes and the response times.
