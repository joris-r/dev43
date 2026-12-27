# Room booking: Page Log in

Route:
- `/login`

View:
1. [email] Email field; initially empty.
2. [password] Password field; initially empty.
3. [message] Initially hidden.
4. [submit] Button "Log in".
5. [signup] Link "Sign up".

## submit-click

On:
- click on ./submit

Does:
- runs /accounts/operations/log-in

Invalid:
- [email]
  - ./message shows the rule of /accounts/model/email/form

Outcomes:
- [rejected]
  - ./message shows "Wrong email or password."
  - ./password emptied
- [logged-in]
  - goes to the page left, or else to Page Day

No answer:
- [lost]
  - ./message shows "You cannot log in now. Try again."

## signup-click

On:
- click on ./signup

Does:
- goes to Page Sign up
