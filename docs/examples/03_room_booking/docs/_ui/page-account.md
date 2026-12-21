# Room booking: Page Account

Route:
- `/account`

View:
1. [header] Component Header.
2. [identity] The `name` and `email` of the last
   ./show/shown; empty before it.
3. [logout] Button "Log out".
4. [delete] Button "Delete account".
5. [message] Initially hidden.
6. [dialog] Dialog Delete account, closed.

Events:
- [show] On arrival:
  - runs /accounts/operations/show-account

  Outcomes:
  - [shown]
    - ./identity shows its result

  No answer:
  - [lost]
    - ./message shows "The account cannot be shown now."

- [logout-click] On click on ./logout:
  - runs /accounts/operations/log-out

  Outcomes:
  - [ended]
    - goes to Page Log in

  No answer:
  - [lost]
    - ./message shows "You cannot log out now. Try again."

- [delete-click] On click on ./delete:
  - opens ./dialog
