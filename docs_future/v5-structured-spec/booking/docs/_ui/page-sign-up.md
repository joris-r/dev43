# Page Sign up

At `/signup`.

- [email] Email field; initially empty.
- [name] Name field; initially empty.
- [password] Password field; initially empty.
- [message] Initially hidden.
  - [login] Link "Log in"; initially hidden.
- [submit] Button "Sign up".

Events:
- [submit:click] Runs /accounts/operations/sign-up.
- [submit:outside] [message] shows "Use your @example.org address.";
  [login] hidden.
- [submit:taken] [message] shows "This email already has an account.
  Log in instead."; [login] shown.
- [submit:created] The browser keeps `token` as its cookie `session`;
  goes to Page Day.
- [login:click] Goes to Page Log in.
