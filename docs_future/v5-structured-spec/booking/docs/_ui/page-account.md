# Page Account

At `/account`.

Data: /accounts/operations/show-account, on arrival.

- [header] Component Header.
- [identity] The user's `name` and `email`.
- [logout] Button "Log out".
  - Runs /accounts/operations/log-out.
- [delete] Button "Delete account": opens [dialog].
- [dialog] Dialog Delete account.

Show account, by case:
- [data:shown] Shown.

Log out, by case:
- [logout:ended] The browser drops its cookie `session`; goes to
  Page Log in.
