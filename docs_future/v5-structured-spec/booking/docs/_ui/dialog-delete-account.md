# Dialog Delete account

- [question] "Delete your account? This cannot be undone."
- [confirm] Button "Delete".
- [keep] Button "Keep".

Events:
- [confirm:click] Runs /accounts/operations/delete-account.
- [confirm:deleted] The browser drops its cookie `session`; goes to
  Page Sign up.
- [keep:click] Closes.
