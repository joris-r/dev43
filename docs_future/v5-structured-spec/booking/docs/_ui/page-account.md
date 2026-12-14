# Page Account

At `/account`.

## View

1. [header] Component Header.
2. [identity] The `name` and `email` of the last
   ./events/show/shown; empty before it.
3. [logout] Button "Log out".
4. [delete] Button "Delete account".
5. [message] Initially hidden.
6. [dialog] Dialog Delete account, closed.

## Events

- [show] On arrival:
  - runs /accounts/operations/show-account

  Outcomes:
  - [shown]
    - ./view/identity shows its result
  - [no-answer]
    - ./view/message shows "The account cannot be shown now."

- [logout] On click on ./view/logout:
  - runs /accounts/operations/log-out

  Outcomes:
  - [ended]
    - the browser drops its cookie `session`
    - goes to Page Log in
  - [no-answer]
    - ./view/message shows "You cannot log out now. Try again."

- [delete] On click on ./view/delete:
  - opens ./view/dialog
