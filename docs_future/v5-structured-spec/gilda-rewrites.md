# Gilda rewrites

The densest rules of Gilda, as they are and rewritten with the
candidates of [README.md](README.md). The meaning is unchanged, but
where a finding says otherwise.

## Findings

- C does most of the work: what a dialog holds as a list, then its
  outcomes, one per line.
- `## General` of `core/operations.md` held five kinds of
  statement; each finds its place:
  - what the notation means, `refused` and `malformed`: stated by
    Dev43 (A, I), no longer by the project;
  - the role of the user: core's abstract operations (I);
  - the session lifecycle: the domain `request`, a case and a
    triggered operation;
  - `[trimmed]`: the types (A);
  - rules some operations apply, `not-member` and `suffixes`: they
    stay in `## General`, under a `###` group (F).
- With H, an operation no longer repeats its inputs `user` and
  `association`, nor its role as a case: its header names it.
- Register's role depends on an input: the member is the user, or
  a manager proposes. Its header gives the least role, Member
  request; the rest stays a case.
- Get schedule's `range` and `default` were not outcomes: they
  computed the range. As a definition of the operation (B), the
  cases hold only the refusal and the result.
- The refresh of a screen, `new-day` and `preferences-again`,
  repeated its signed-out and failing displays: stated once (J).
  - Changed: `preferences-again-signed-out` led to Sign in; it now
    shows as /core/ui/access/action. To check that they are the
    same.
- Grouping what a menu shows by state reorders it: the Occurrence
  menu keeps its order, one item per condition.
- A rule in a list of contents read as one more content: in
  `delete` and `local-name`, the contents are numbered, the rules
  bulleted after them (G).
- The layout makes a reader settle each ambiguity:
  - `suffixes`: whose member name is cut;
  - Schedule `past`: where "This day is past." shows.
- The layout shows what is missing:
  - Get schedule, the default range: without a planning period,
    the end of the range has no second term. Unstated in the
    original as well.
- A sentence the layout makes a consequence goes, by the silver
  rule: `saved-value`'s "A refused or failed save does not change
  it".

## request: the request

New domain, from `## General` of `core/operations.md`.

Original:

```
## General

The screens run every operation on the server: an input `user` is
the signed-in user of the request, and an input `association` the
association of the screen.

- [refused] A refused operation changes nothing, but what its case
  says.
- [malformed] An input other than `user` and `association` missing or
  not of its type, a display name, a local name or a name whose trimmed
  form is not a /core/model/name, or an email that is not valid or is
  longer than /core/model/user/email-long allows: refused. An id naming
  nothing, whatever its form, is not malformed when a case refuses it
  for that.
- [trimmed] A display name, a local name or a name given is stored as
  its trimmed form.
- [signed-out] Signed out, an operation with an input `user`:
  refused.
- [unknown-association] An input `association` that does not exist:
  refused.
- [stays-deleted] A deleted session is never stored again, not even
  by a request made with it before its deletion.
- [shared-expiry] A shared session is deleted 6 hours after its
  `created_at`; a request made with it then is signed out.
- [manager] In an operation that applies it, a user who is not a
  manager of the association: refused.
- [member] In an operation that applies it, a user who is not a
  member of the association: refused.
- [not-member] In an operation that applies it, a `member` given that
  is no user, or a user who is not a member of the association:
  refused.
- [suffixes] In an operation that applies it, a member gets a member
  name in an association where another member has the same member
  name, or another member whose display name is the same as the
  member's member name has a variant of it as member name: each other member who has the same member name
  gets as local name their member name followed by `-<n>`, then the
  member does. The member name is first cut to its longest start that,
  followed by `-<n>`, fits /core/model/name/long, and trimmed; each
  `<n>` is the smallest number from 1 such that no member there has a
  member name the same as the result. The order among those members is left free.
```

Rewrite, `request/operations.md`:

```
## Signed-in request

Abstract.

Inputs:
- `user: /core/model/user`, the user of the request's session.

Cases:
1. [signed-out] Refused, any of:
   - no session;
   - a shared session, 6 hours past its `created_at`.
2. [open] Otherwise: as the operation extending it says.

Then:
- [stays-deleted] A session deleted while the request runs is not
  stored again by it.

## Expire shared session

Trigger: 6 hours after a shared session's `created_at`.

Cases:
- [expired] The session is deleted.
```

Rewrite, `core/operations.md`:

```
## General

### Rules an operation applies by citing them

- [not-member] The `member` given is no user, or not a member of the
  association: refused.
- [suffixes] When a member gets the member name N in an association:
  - Clash, any of:
    - another member there has a member name the same as N;
    - another member whose display name is the same as N has a
      variant of N as member name.
  - On a clash, each other member whose member name is the same
    as N, then the member, gets the local name `<base>-<n>`:
    - <base>: their member name, cut to its longest start such
      that `<base>-<n>` fits /core/model/name/long, then trimmed;
    - <n>: the smallest number from 1 such that no member there
      has a member name the same as `<base>-<n>`.
  - The order among the renamed members is left free.

## Association request

Abstract.

Extends /request/operations/signed-in-request.

Inputs:
- `association: /core/model/association`, the association of the
  screen.

Cases:
1. [unknown-association] The association does not exist: refused.
2. [open] Otherwise: as the operation extending it says.

## Member request

Abstract.

Extends /core/operations/association-request.

Cases:
1. [member] The user is not a member of the association: refused.
2. [open] Otherwise: as the operation extending it says.

## Manager request

Abstract.

Extends /core/operations/member-request.

Cases:
1. [manager] The user is not a manager of the association: refused.
2. [open] Otherwise: as the operation extending it says.
```

Notes:
- `[refused]` and `[malformed]` go: Dev43 states them, as the
  meaning of a refused case and of a typed input.
- `[trimmed]`, the validity of names and emails, and `[id]` move
  into the types (A).
- Manager request extends Member request: a manager is assumed to
  be a member. If not, it extends Association request.
- The two expiry statements of `[shared-expiry]` become a case of
  Signed-in request and a triggered operation.

## core/model.md: types

Original:

```
## Name

A string naming an association or a user.

- [trimmed] Neither empty nor starting or ending with a blank
  character.
- [long] At most 100 characters (Unicode code points).
```

Rewrite, with A:

```
## Name

A string naming an association or a user.

- [trimmed] Neither empty nor starting or ending with a blank
  character.
- [long] At most 100 characters (Unicode code points).
- [input] Given as input: valid when its trimmed form is a Name;
  stored as that trimmed form.

## Email

- [input] Valid as an email, at most 320 characters.

## Id

- [input] Any string. One naming nothing is refused by a case of
  the operation, not as not of its type.
```

A display name and a local name are inputs of type Name.

## planning/model.md: Registration definitions

Original:

```
A registration that is not cancelled is obsolete when no occurrence
has its date, start and end. A member's registration count is the
number of their registrations dated within the planning period, both
dates included, `proposed` or `confirmed`, and not obsolete.
A registration's name is the member name of its user in the
association while they are a member of it, else their display name.
```

Rewrite, with B and C:

```
Definitions:
- [obsolete] A registration is obsolete when, all of:
  - it is not cancelled;
  - no occurrence has its date, start and end.
- [count] A member's registration count: the number of their
  registrations that are, all of:
  - dated within the planning period, both dates included;
  - `proposed` or `confirmed`;
  - not obsolete.
- [name] A registration's name, the first that holds:
  1. while its user is a member of the association: their member
     name in it;
  2. their display name.
```

## planning/operations.md: Get schedule, Register

Original:

```
## Get schedule

The occurrences, obsolete registrations, closures and closed days
between two dates, both included.

Inputs:
- `user: /core/model/user`
- `association: /core/model/association`
- `first: optional date`
- `last: optional date`

Cases:
1. [member] /core/operations/general/member applies.
2. [reversed] Both dates, last before first: refused.
3. [range] Both dates: that range.
4. [default] Otherwise: the range starts on the Monday of the week
   before today's and spans six weeks, and more if needed to reach the
   end of the week after the one that holds the planning period's last
   date.

Then:
- [result] After /planning/operations/get-schedule/range or
  /planning/operations/get-schedule/default:
  - [registration] an occurrence's registration is the one that is not
    cancelled; else the cancelled one created last; else none;
  - [closures] the closures are those that cover at least one date of
    the range;
  - [closed-days] the closed days are the dates of the range that a
    closure covers and that fall on the weekday of a slot;
  - [order] occurrences and obsolete registrations are sorted by date,
    then start.

## Register

Inputs:
- `user: /core/model/user`
- `association: /core/model/association`
- `member: /core/model/user`
- `date: date`
- `start: time`
- `end: time`
- `replacing: optional /planning/model/registration`, the registration
  it replaces.

Cases:
1. [member] /core/operations/general/member applies.
2. [other] /planning/operations/general/other applies.
3. [not-member] /core/operations/general/not-member applies.
4. [past] The date is before today: refused.
5. [no-occurrence] No occurrence has this date, start and end: refused.
6. [taken] The occurrence already holds a registration that is not
   cancelled, unless that registration is `replacing` and its user is
   not the member: refused.
7. [self] The member is the user: a registration is stored for them on
   the occurrence, `confirmed`, created now, with an id no
   registration has.
8. [proposed] Otherwise, the user being a manager: stored the same,
   `proposed`.

Then:
- [replaced] After /planning/operations/register/self or
  /planning/operations/register/proposed: the occurrence's registration
  that was not cancelled before, if any, becomes `cancelled`.
```

Rewrite, with B, C and H:

```
## Get schedule

The occurrences, obsolete registrations, closures and closed days of
a range of dates.

Extends /core/operations/member-request.

Inputs:
- `first: optional date`
- `last: optional date`

Definitions:
- [range] The range, both dates included, the first that holds:
  1. both dates given: from first to last;
  2. from the Monday of the week before today's, to the later of:
     - the end of its sixth week;
     - the end of the week after the one that holds the planning
       period's last date.

Cases:
1. [reversed] Both dates, last before first: refused.
2. [listed] Otherwise, for the range:
   - [registration] An occurrence's registration, the first that
     holds:
     1. its registration that is not cancelled;
     2. its cancelled registration created last;
     3. none.
   - [closures] The closures: those that cover at least one date of
     the range.
   - [closed-days] The closed days: the dates of the range that are,
     all of:
     - covered by a closure;
     - on the weekday of a slot.
   - [order] Occurrences and obsolete registrations: by date, then
     start.

## Register

Extends /core/operations/member-request.

Inputs:
- `member: /core/model/user`
- `date: date`
- `start: time`
- `end: time`
- `replacing: optional /planning/model/registration`, the
  registration it replaces.

Cases:
1. [other] /planning/operations/general/other applies.
2. [not-member] /core/operations/general/not-member applies.
3. [past] The date is before today: refused.
4. [no-occurrence] No occurrence has this date, start and end:
   refused.
5. [taken] The occurrence holds a registration that is not
   cancelled: refused.
   - Unless, all of:
     - that registration is `replacing`;
     - its user is not the member.
6. [self] The member is the user: a registration is stored:
   - for them, on the occurrence;
   - `confirmed`, created now;
   - with an id no registration has.
7. [proposed] Otherwise, the user being a manager: stored the same,
   `proposed`.

Then:
- [replaced] After /planning/operations/register/self or
  /planning/operations/register/proposed: the occurrence's
  registration that was not cancelled before, if any, becomes
  `cancelled`.
```

## core/ui.md: General

New, J:

```
- [refresh] A refresh: the screen shows its data again from the
  operation it names, without a reload. Its outcomes:
  - success: as the rule that names it says;
  - refused as /request/operations/signed-in-request/signed-out: as
    /core/ui/access/action;
  - otherwise refused, or failing: the screen stays as it was, with
    no message.
```

## planning/ui.md: Slots

Original:

```
  - [follow] Changing From moves To by the same amount, around the
    clock: from 09:00–10:00, From set to 23:30 puts To at 00:30. The
    amount is counted from From's last time, if From was emptied in
    between; an empty To stays empty.
```

```
- [preferences-again] When the screen, opened by a manager, shows
  again after being hidden, once no save of "Members' preferences"
  runs, the first that holds:
  1. [preferences-again-signed-out] Signed out by then: it leads to
     Sign in.
  2. [preferences-again-failed] The user no longer a manager of the
     association, or failing: the screen stays as it was, with no
     message.
  3. [preferences-again-shown] Otherwise: "Members' preferences" shows
     again as it now is, its members, slots and values, without a
     reload; each selector then shows its value as
     /planning/ui/my-availability/saved-value, with the value it
     showed again with for the value it opened with.
```

Rewrite, with C and J:

```
  - [follow] Changing From moves To by the same amount, around the
    clock:
    - From emptied in between: the amount counts from From's last
      time;
    - an empty To stays empty.

    E.g. from 09:00–10:00, From set to 23:30 puts To at 00:30.
```

```
- [preferences-again] The screen, opened by a manager, refreshes
  "Members' preferences" when it shows again after being hidden,
  once no save of it runs. On success:
  - it shows as it now is: its members, slots and values;
  - each selector then shows its value as
    /planning/ui/my-availability/saved-value, the value it showed
    again with standing for the value it opened with.
```

## planning/ui.md: My availability

Original:

```
  - [saved-value] While a save of the selector runs, it shows the last
    value chosen. Once none runs, it shows the value of the save that
    succeeded last, in the order the answers came, or else the value
    it opened with: a refused or failed save does not change it.
```

Rewrite, with C:

```
  - [saved-value] The selector shows:
    - while a save of it runs: the last value chosen;
    - once none runs, the first that holds:
      1. the value of the save that succeeded last, in the order the
         answers came;
      2. the value it opened with.
```

## planning/ui.md: Schedule

Original:

```
- [period-lines] When a planning period is set, a line "Planning start
  · <date>" sits just before the week that holds its first date, and a
  line "Planning end · <date>" just after the week that holds its last
  date. A line whose week is not shown is not shown. Lines at the same
  place come in this order: Planning end, Today, Planning start.
```

```
- [past] In the Occurrence menu, /planning/operations/register/past
  and /planning/operations/change-registration/past: "This day is
  past.", in the menu, or in its confirmation for "Cancel registration…",
  /planning/ui/occurrence-menu/move or
  /planning/ui/occurrence-menu/take-over-ask;
  the Schedule shows its weeks again at once, as
  /planning/ui/schedule/new-day.
- [taken] In the Occurrence menu, /planning/operations/register/taken:
  the Schedule shows its weeks again at once, as
  /planning/ui/schedule/new-day.
- [new-day] Once today changes while the Schedule is open, it shows
  the same weeks again, More weeks included, from
  /planning/operations/get-schedule with their dates, without a
  reload: its Today line, its days before today and the occurrences
  that open the menu follow the new today. It does so within a minute
  of the change, or of the screen showing again when it was hidden
  then. An open menu or confirmation stays open. When More weeks runs
  at the same time, which weeks it then shows is left free.
  - [new-day-signed-out] Refused as
    /core/operations/general/signed-out: as /core/ui/access/action.
  - [new-day-failed] Otherwise refused, or failing: the Schedule stays
    as it was, with no message.
```

Rewrite, with C, E and J:

```
- [period-lines] With a planning period set:
  - "Planning start · <date>": just before the week that holds its
    first date;
  - "Planning end · <date>": just after the week that holds its last
    date;
  - a line whose week is not shown is not shown;
  - lines at the same place, in this order: Planning end, Today,
    Planning start.
```

```
- [past] In the Occurrence menu, on register's or
  change-registration's case `past`:
  - "This day is past." shows, the first that holds:
    1. the try came from a confirmation, that of "Cancel
       registration…", /planning/ui/occurrence-menu/move or
       /planning/ui/occurrence-menu/take-over-ask: in it;
    2. in the menu;
  - the Schedule shows its weeks again at once, as
    /planning/ui/schedule/new-day.
- [taken] In the Occurrence menu, on register's case `taken`: the
  Schedule shows its weeks again at once, as
  /planning/ui/schedule/new-day.
- [new-day] When today changes while the Schedule is open, it
  refreshes the same weeks, More weeks included, from
  /planning/operations/get-schedule with their dates:
  - within a minute of the change, or of the screen showing again
    when it was hidden then;
  - on success, its Today line, its days before today and the
    occurrences that open the menu follow the new today;
  - an open menu or confirmation stays open;
  - More weeks running at the same time: which weeks it then shows
    is left free.
```

## planning/ui.md: Occurrence menu

Original:

```
## Occurrence menu

Opened on an occurrence or an obsolete registration of Schedule;
mockup in `_design/occurrence-menu.html`.

Shows:
- [title] Its day and times, e.g. "Thu 29 Oct · 10–13".
- [free] Free or cancelled: "Sign up"; to a manager, also the
  members' member names, under "Propose to:".
  - [count] Each name is followed by the member's registration count
    in parentheses, e.g. "Alice (2)"; without a planning period, no
    count.
  - [absent] A member is absent when one of their absences covers the
    occurrence's date. An absent member's name has an absence icon,
    whose text is "Absent <first> – <last>", the absence covering the
    date, e.g. "Absent Mon 9 Nov 2026 – Sun 15 Nov 2026"; in French,
    "Absent du lun. 9 nov. 2026 au dim. 15 nov. 2026".
  - [absent-day] For an absence of a single day: "Absent <date>".
  - [note] A member who has a note has a note icon
    named "Note", in French "Note", whose text is the note, given as
    its description.
  - [order] The names are sorted by the member's preference for the
    occurrence's slot: Preferred, Possible, none stated, Unavailable,
    then absent members whatever their preference; then by fewest
    registrations, as /planning/model/registration defines the count;
    then by member name, as /ui/name-order.
- [confirm] A proposed registration that is not obsolete, the user's
  own, or any to a manager: "Confirm".
- [cancel] A registration that is not cancelled, the user's own, or
  any to a manager: "Cancel registration…".
- [taken-names] An occurrence whose registration is not cancelled, to
  a manager: also the members' member names but that of the
  registration's member, as /planning/ui/occurrence-menu/free shows
  them.
- [take-over] An occurrence whose registration is not cancelled and
  is another member's, to a volunteer: "Take over this slot…".
```

Rewrite, with C, D and F:

```
## Occurrence menu

Opened on an occurrence or an obsolete registration of Schedule;
mockup in `_design/occurrence-menu.html`.

Shows, top to bottom:
- [title] Its day and times, e.g. "Thu 29 Oct · 10–13".
- [free] Its registration none or cancelled: "Sign up"; to a
  manager, also the members' names, under "Propose to:".
- [confirm] Its registration proposed and not obsolete, to a
  manager or on the user's own: "Confirm".
- [cancel] Its registration not cancelled, to a manager or on the
  user's own: "Cancel registration…".
- [taken-names] Its registration not cancelled, to a manager: the
  members' names, but the registered member's.
- [take-over] Its registration not cancelled and another member's,
  to a volunteer: "Take over this slot…".

### The members' names

- [count] Each is followed by the member's registration count in
  parentheses, e.g. "Alice (2)"; without a planning period, no count.
- [absent] A member is absent when one of their absences covers the
  occurrence's date. Their name has an absence icon, whose text, the
  first that holds:
  1. [absent-day] for an absence of a single day: "Absent <date>";
  2. "Absent <first> – <last>", the absence covering the date.

  E.g. "Absent Mon 9 Nov 2026 – Sun 15 Nov 2026"; in French, "Absent
  du lun. 9 nov. 2026 au dim. 15 nov. 2026".
- [note] A member who has a note: a note icon named "Note", in French
  "Note", whose text is the note, given as its description.
- [order] Sorted by, in turn:
  1. the member's preference for the occurrence's slot: Preferred,
     Possible, none stated, Unavailable; absent members last,
     whatever their preference;
  2. fewest registrations, as /planning/model/registration/count;
  3. member name, as /ui/name-order.
```

## core/ui.md: Header, password and name

Original:

```
- [password] "Set a password" and "Change my password" open the dialog
  of that name: its proof, unless the request's session was granted
  when the page was shown, then New password and "Save". The proof:
  - [current] for a user with a password, Current password;
  - [code] for a user without one, "To confirm it's you, we will send
    a code to <email>." with "Send me a code"; once a code is sent,
    "We sent a 6-digit code to <email>. It is valid for 30 minutes.",
    Code and "Send a new code" in their place.
```

```
- [save] "Save" runs /core/operations/set-password with New password,
  and Current password or Code when shown:
  - [set] success: "Your password is set. Your other sessions are
    signed out."; the menu then has "Change my password", whose dialog
    shows Current password;
  - [short] /core/operations/set-password/short-password: "Use at
    least 8 characters.";
  - [long] /core/operations/set-password/long-password: "Use at most
    128 characters.";
  - [common] /core/operations/set-password/common-password: "This
    password is too common. Choose another.";
  - [no-proof] /core/operations/set-password/no-proof: the dialog
    shows the proof for the user as they are then, with "Confirm it's
    you to continue." above "Save";
  - [wrong-password] /core/operations/set-password/wrong-password:
    "Wrong password.";
  - [paused] /core/operations/set-password/paused: "Too many wrong
    passwords. Sign in again with a code, or try again in 15
    minutes.";
  - [invalid] /core/operations/set-password/invalid: "This code is no
    longer valid. Send a new code.";
  - [wrong-code] /core/operations/set-password/wrong-code: "Wrong
    code."
- [change-name] "Change my name" opens the dialog "Change my name": Display
  name, filled with the user's display name, and "Save", enabled only
  when Display name is not blank. "Save" with a Display name whose
  trimmed form is the user's display name, letter for letter, closes
  the dialog and changes nothing; with another, it runs
  /core/operations/change-display-name with Display name:
  - [changed] success: the header shows the new display name, and
    "You are now <name>.", with the name as stored;
  - [taken] /core/operations/change-display-name/taken: "Another member
    of <association> already has this name, or one too close to it.",
    with the association's name it answers.
```

Rewrite, with C, D, E and G:

```
- [password] "Set a password" and "Change my password" open the
  dialog of that name, top to bottom:
  1. its proof, unless the request's session was granted when the
     page was shown;
  2. New password;
  3. "Save".

  - [current] The proof, for a user with a password: Current
    password.
  - [code] The proof, for a user without one:
    - at first: "To confirm it's you, we will send a code to
      <email>." and "Send me a code";
    - once a code is sent, in their place: "We sent a 6-digit code
      to <email>. It is valid for 30 minutes.", Code and "Send a new
      code".
```

```
- [save] "Save" runs /core/operations/set-password with New password,
  and Current password or Code when shown, by its case:
  - [set] success: "Your password is set. Your other sessions are
    signed out."; the menu then has "Change my password", whose
    dialog shows Current password;
  - [short] short-password: "Use at least 8 characters.";
  - [long] long-password: "Use at most 128 characters.";
  - [common] common-password: "This password is too common. Choose
    another.";
  - [no-proof] no-proof: the dialog shows the proof for the user as
    they are then, with "Confirm it's you to continue." above "Save";
  - [wrong-password] wrong-password: "Wrong password.";
  - [paused] paused: "Too many wrong passwords. Sign in again with a
    code, or try again in 15 minutes.";
  - [invalid] invalid: "This code is no longer valid. Send a new
    code.";
  - [wrong-code] wrong-code: "Wrong code."

- [change-name] "Change my name" opens the dialog "Change my name",
  top to bottom:
  1. Display name, filled with the user's display name;
  2. "Save", enabled only when Display name is not blank.

  - [same-name] "Save" with a Display name whose trimmed form is the
    user's display name, letter for letter: closes the dialog and
    changes nothing.
  - [run] "Save" with another: runs
    /core/operations/change-display-name with Display name, by its
    case:
    - [changed] success: the header shows the new display name, and
      "You are now <name>.", <name> as stored;
    - [taken] taken: "Another member of <association> already has
      this name, or one too close to it.", <association> the
      association's name it answers.
```

## core/ui.md: Association, delete and local name

Original:

```
- [delete] "Delete the association" asks "Delete <name>? Its schedule
  and its members' registrations are erased. This cannot be undone."
  with a field "Type the association's name to confirm" and "Delete",
  enabled only when the field holds exactly the <name> of the
  question, the name the screen shows, even when the association was
  renamed since the screen opened.
  Confirming runs /core/operations/delete-association, leads to My
  associations and shows "<name> is deleted."
  - [delete-focus] It opens with the focus on that field.
  - [delete-refused] Refused: Association shows again, as it now is.
  - [deleted-name] The <name> of "<name> is deleted." is the
    association's name when it was deleted.
- [local-name] "Change my name here" opens the dialog "My name in
  <association>": "Other members see this name here.", Name, filled
  with the user's member name, and "Save", enabled only
  when Name is not blank; with a local name, also "Use my display name
  (<display name>)".
  - [local-saved] "Save" with a Name whose trimmed form is other than
    the user's member name, letter for letter, runs
    /core/operations/set-local-name with Name; "Use my display name"
    runs it without a name. On success, the list shows the user's new
    member name, and "You are <name> here.", with the name as stored.
  - [local-same] "Save" with a Name whose trimmed form is the user's
    member name, letter for letter, closes the dialog and
    changes nothing.
  - [local-taken] /core/operations/set-local-name/taken: "Another
    member already has this name here, or one too close to it."
```

Rewrite, with C, D and G:

```
- [delete] "Delete the association" asks, top to bottom, <name>
  being the name the screen shows, even when the association was
  renamed since the screen opened:
  1. "Delete <name>? Its schedule and its members' registrations are
     erased. This cannot be undone.";
  2. a field "Type the association's name to confirm";
  3. "Delete", enabled only when the field holds exactly <name>.

  - [delete-focus] It opens with the focus on that field.
  - [delete-confirmed] Confirming runs
    /core/operations/delete-association, by its case:
    - success: leads to My associations and shows "<name> is
      deleted.";
    - [delete-refused] refused: Association shows again, as it now
      is.
  - [deleted-name] The <name> of "<name> is deleted." is the
    association's name when it was deleted.
- [local-name] "Change my name here" opens the dialog "My name in
  <association>", top to bottom:
  1. "Other members see this name here.";
  2. Name, filled with the user's member name;
  3. "Save", enabled only when Name is not blank;
  4. with a local name: "Use my display name (<display name>)".

  - [local-same] "Save" with a Name whose trimmed form is the user's
    member name, letter for letter: closes the dialog and changes
    nothing.
  - [local-saved] /core/operations/set-local-name runs:
    - with Name, on "Save" with another Name;
    - without a name, on "Use my display name".

    On success: the list shows the user's new member name, and "You
    are <name> here.", <name> as stored.
  - [local-taken] /core/operations/set-local-name/taken: "Another
    member already has this name here, or one too close to it."
```

Tags added: `same-name`, `run`, `delete-confirmed`, so that no rule
sits untagged among tagged ones.
