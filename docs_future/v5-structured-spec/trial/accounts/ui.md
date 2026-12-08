# UI

## Login screen

At `/login`.

Shows, top to bottom:
1. [form]
   1. the heading "Log in";
   2. a "Name" field;
   3. a "Password" field;
   4. a "Log in" button.
2. [message] After a failed login, its message.

- [alert] The message has the ARIA role `alert`.

Actions:
- [log-in] "Log in": runs /accounts/operations/log-in with the fields,
  by its case:
  - [accepted:accepted] goes to `/`;
  - [rejected:rejected] the message reads "Invalid name or password.",
    and the password field is emptied;
  - [failed:refused] or no answer: the message reads "The login could
    not be sent; try again."

## Header bar

Shows, left to right:
1. [home] "Minikan", a link to `/`.
2. [user] The name of the requesting user, from
   /accounts/operations/show-session.
3. [logout-button] A "Log out" button.

- [no-name] Show session failed other than with 401: no name.

Actions:
- [log-out] "Log out": runs /accounts/operations/log-out, by its case:
  - [ended:success] goes to `/login`;
  - [failed:refused] other than with 401, or no answer: the screen
    stays, and /ui/banner reads "The logout failed; the session is
    still open."

## Session ended

- [unauthenticated] On a screen showing /accounts/ui/header-bar, any
  API answer 401, the screen's first load included:
  - goes to `/login`;
  - without /ui/banner.
