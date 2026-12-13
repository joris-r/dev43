# Page Account

At `/account`.

- [header] Component Header.
- [identity] The `name` and `email` of the last [data:shown]; empty
  before it.
- [logout] Button "Log out".
- [delete] Button "Delete account".
- [dialog] Dialog Delete account, closed.

Events:
- [arrive] Runs /accounts/operations/show-account.
- [data:shown] [identity] shows its result.
- [logout:click] Runs /accounts/operations/log-out.
- [logout:ended] The browser drops its cookie `session`; goes to
  Page Log in.
- [delete:click] Opens [dialog].
