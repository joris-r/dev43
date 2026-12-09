# Dialog Delete account

- [question] "Delete your account? This cannot be undone."
- [confirm] Button "Delete".
  - Runs /accounts/operations/delete-account.
- [keep] Button "Keep": closes.

Delete account, by case:
- [confirm:deleted] The browser drops its cookie `session`; goes to
  Page Sign up.
