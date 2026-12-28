# Room booking: api-browser

Part:
- /common/technical/browser

## Keep token

Trigger:
- [given] On an answer of the server that sets the cookie `session`.

Runs:
- /accounts/operations/keep-token

With:
- `token`: the value of the cookie.

Answers:
- [kept] Nothing.

## Forget token

Trigger:
- [cleared] On an answer of the server that clears the cookie `session`, or
  7 days after the one that set it.

Runs:
- /accounts/operations/forget-token

Answers:
- [forgotten] Nothing.
