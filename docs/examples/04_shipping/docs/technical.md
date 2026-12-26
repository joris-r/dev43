# Shipping quote: technical

Stack:
- TypeScript, Node 22; no storage.

Architecture:
- The server and the command share the quote function; neither calls the
  other.

Runs on:
- /technical/server
- /technical/command

Conventions:
- Amounts in integer cents in the code, never floating point.

Test levels:
- Unit: Vitest runs the quote function; it observes the results, and
  cannot observe the HTTP answers or the command's output.
- Black box: Vitest calls the running server over HTTP, and runs the
  command `ship` as a process; it observes the answers, the output
  and the exit codes.

Test budget:
- Unit: at most 10 s on 4 cores.
- Black box: at most 1 min on 4 cores.

Checks:
- Full: `npm run check`, running Vitest, ESLint, tsc and npm audit.

## Server

Role:
- The HTTP endpoint, for the website.

Stack:
- Fastify, in one container, behind the carrier's gateway.
- [!gateway] The carrier's gateway limits requests per address.

## Command

Role:
- `ship`, for the counter staff.
