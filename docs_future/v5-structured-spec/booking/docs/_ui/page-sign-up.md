# Page Sign up

At `/signup`.

## View

1. [email] Email field; initially empty.
2. [name] Name field; initially empty.
3. [password] Password field; initially empty.
4. [message] Initially hidden.
   1. [login] Link "Log in"; initially hidden.
5. [submit] Button "Sign up".

## Events

- [submit] On click on ./view/submit:
  - runs /accounts/operations/sign-up

  Outcomes:
  - [invalid-email]
    - ./view/message shows the rule of /accounts/model/email/form
    - ./view/login hidden
  - [invalid-name]
    - ./view/message shows the rule of /accounts/model/name/form
    - ./view/login hidden
  - [invalid-password]
    - ./view/message shows the rule of /accounts/model/password/length
    - ./view/login hidden
  - [outside]
    - ./view/message shows "Use your @example.org address."
    - ./view/login hidden
  - [taken]
    - ./view/message shows "This email already has an account. Log in instead."
    - ./view/login shown
  - [created]
    - the browser keeps `token` as its cookie `session`
    - goes to Page Day
  - [no-answer]
    - ./view/message shows "You cannot sign up now. Try again."
    - ./view/login hidden

- [login] On click on ./view/login:
  - goes to Page Log in
