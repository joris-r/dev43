# Room booking: Dialog Delete account

View:
1. [question] "Delete your account? This cannot be undone."
2. [message] Initially hidden.
3. [confirm] Button "Delete".
4. [keep] Button "Keep".

Events:
- [confirm-click] On click on ./confirm:
  - runs /accounts/operations/delete-account

  Outcomes:
  - [deleted]
    - goes to Page Sign up

  No answer:
  - [lost]
    - ./message shows "The account cannot be deleted now. Try again."

- [keep-click] On click on ./keep:
  - closes
