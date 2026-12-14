# Page Log in

At `/login`.

## View

1. [email] Email field; initially empty.
2. [password] Password field; initially empty.
3. [message] Initially hidden.
4. [submit] Button "Log in".
5. [signup] Link "Sign up".

## Events

- [submit] On click on ./view/submit:
  - runs /accounts/operations/log-in

  Outcomes:
  - [invalid-email]
    - ./view/message shows the rule of /accounts/model/email/form
  - [rejected]
    - ./view/message shows "Wrong email or password."
    - ./view/password emptied
  - [logged-in]
    - the browser keeps `token` as its cookie `session`
    - goes to the page left, or else to Page Day
  - [no-answer]
    - ./view/message shows "You cannot log in now. Try again."

- [signup] On click on ./view/signup:
  - goes to Page Sign up
