# Page Sign up

At `/signup`.

- [email] Email field.
- [name] Name field.
- [password] Password field.
- [message] By case:
  - after [submit:outside], "Use your @example.org address.";
  - after [submit:taken], "This email already has an account. Log in
    instead."
    - [login] Link "Log in": goes to Page Log in.
- [submit] Button "Sign up".
  - Runs /accounts/operations/sign-up.

Sign up, by case:
- [submit:outside] [message] shown.
- [submit:taken] [message] shown.
- [submit:created] The browser keeps `token` as its cookie `session`;
  goes to Page Day.
