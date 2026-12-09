# Page Log in

At `/login`.

- [email] Email field.
- [password] Password field.
- [message] "Wrong email or password.", after [submit:rejected].
- [submit] Button "Log in".
  - Runs /accounts/operations/log-in.
- [signup] Link "Sign up": goes to Page Sign up.

Log in, by case:
- [submit:rejected] [message] shown, [password] emptied.
- [submit:logged-in] The browser keeps `token` as its cookie
  `session`; goes to the page left, or else to Page Day.
