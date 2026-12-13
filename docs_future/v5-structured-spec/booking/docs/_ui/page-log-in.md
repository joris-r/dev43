# Page Log in

At `/login`.

- [email] Email field; initially empty.
- [password] Password field; initially empty.
- [message] Initially hidden.
- [submit] Button "Log in".
- [signup] Link "Sign up".

Events:
- [submit:click] Runs /accounts/operations/log-in.
- [submit:rejected] [message] shows "Wrong email or password.";
  [password] emptied.
- [submit:logged-in] The browser keeps `token` as its cookie
  `session`; goes to the page left, or else to Page Day.
- [signup:click] Goes to Page Sign up.
