# Dialog Delete account

## View

1. [question] "Delete your account? This cannot be undone."
2. [message] Initially hidden.
3. [confirm] Button "Delete".
4. [keep] Button "Keep".

## Events

- [confirm] On click on ./view/confirm:
  - runs /accounts/operations/delete-account

  Outcomes:
  - [deleted]
    - the browser drops its cookie `session`
    - goes to Page Sign up
  - [no-answer]
    - ./view/message shows "The account cannot be deleted now. Try again."

- [keep] On click on ./view/keep:
  - closes
