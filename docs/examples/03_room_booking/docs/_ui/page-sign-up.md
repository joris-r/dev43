# Room booking: Page Sign up

Route:
- `/signup`

View:
1. [email] Email field; initially empty.
2. [name] Name field; initially empty.
3. [password] Password field; initially empty.
4. [message] Initially hidden.
   1. [login] Link "Log in"; initially hidden.
5. [submit] Button "Sign up".

Events:
- [submit-click] On click on ./submit:
  - runs /accounts/operations/sign-up

  Invalid:
  1. [email]
     - ./message shows the rule of /accounts/model/email/form
     - ./login hidden
  2. [name]
     - ./message shows the rule of /accounts/model/name/form
     - ./login hidden
  3. [password]
     - ./message shows the rule of /accounts/model/password/length
     - ./login hidden

  Outcomes:
  - [outside]
    - ./message shows "Use your @example.org address."
    - ./login hidden
  - [taken]
    - ./message shows "This email already has an account. Log in instead."
    - ./login shown
  - [created]
    - goes to Page Day

  No answer:
  - [lost]
    - ./message shows "You cannot sign up now. Try again."
    - ./login hidden

- [login-click] On click on ./login:
  - goes to Page Log in
