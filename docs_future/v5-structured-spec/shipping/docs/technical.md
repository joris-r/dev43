# Technical

## Stack

- TypeScript, Node 22, Fastify.
- No storage.
- One container, behind the carrier's gateway.

## Architecture

- The HTTP server and the command `ship` call the same quote function.

## Conventions

- Amounts in integer cents in the code, never floating point.

## Tests

- Unit: Vitest runs the quote function.
- Black box: Vitest calls the running server over HTTP, and runs the
  command `ship` as a process.
- The full check: `npm run check`, running Vitest, ESLint, tsc and
  npm audit.
