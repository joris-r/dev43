# Trial: room booking

A test case from scratch in the form of
[docs/specification/](../../../docs/specification/README.md) and
[layout-v5.md](../layout-v5.md): [docs/](docs/README.md). Two domains,
the three interfaces, two same-name extensions (Delete account, Clean
up), new-name extensions of Signed-in request.

Updated to the form of 2026-12-15: `Effect:`, the caller as a visitor,
the page calls in `api.md`, `outbound.md` as specified.

## Reading test

1. Can Ben cancel Ana's booking? What does he see?
2. What happens to Ana's bookings when she deletes her account?
3. Review the Day page and its booking form.

## Findings

Gaps of the layout, with what the trial did:

1. Types shared by domains (Instant, Date): no place. Closed: a
   domain of their own, `time/`; the root is the whole software and
   no domain depends on it.
2. A result type not stored (Busy slot): `model.md` holds only the
   data. Closed: data not stored is data too; its section holds its
   shape, the operation computes it.
3. A compound guard ("When any of:" with a list) collides with the
   `Change:` and `Result:` items of its case. Named as a definition
   instead: `[signed-in]`, `[known]`, `[valid]`.
   Closed: the guard is the case's first item.
4. An extension uses the definitions of the operation it extends
   (`the user`): allowed, unstated.
5. The page-to-server calls have no document, yet they carry the
   session cookie, its flags, and the abuse scenario "Foreign cancel",
   which has no interface to cite. Cookie put in `ui.md` `## General`.
   Closed: the page calls are calls of `api.md`; the cookie is in its
   `## General`, the session a field of the visitor.
6. `ui.md` has no slot for what every call takes implicitly (session,
   clock), as `api.md` has. Put as `[session]` in `## General`.
   Closed: the skeleton of `## General` has it.
7. `## General` of `accounts/ui.md` holds `[unauthenticated]` for
   the pages of `bookings/` too: across domains, unstated.
8. A trigger outside any state: on arrival, every 60 seconds. The
   form is "In <state>, <trigger>". Written "On arrival".
   Closed: the events `[arrive]` and `Every <duration>:`.
9. A case the UI cannot reach still needs its event line
   (`[!book:invalid]`): a `!` tag only to satisfy the rule.
10. A dependent domain cannot add to an element of the UI it extends:
    the deletion dialog cannot say "and all your bookings".
11. A same-name extension: the cron runs the bookings path, the page
    the accounts path, of the same operation. Either reads, the
    choice is free.
12. Shown from the clock, not a field nor a result: greyed quarter
    hours, the "Cancel" button of a started booking. Closed: an
    element may follow the clock.
13. `security.md` threats are grouped by boundary; a stolen database
    crosses none. Added a boundary "Stored data".
14. A component held by pages of two domains (Header, on Day and
    Account): a domain cannot hold it for the other. The whole UI
    merged at the top level, paths `/ui/…`, as finding 1;
    this also closes 7. The layout leaves the split to the project:
    here, the screens do not follow the domains.

What fits well:

- The cases of Book and Cancel read as a checklist; the UI lists one
  event per case, so none is forgotten.
- The UI as elements, then events: each event names what it changes,
  the rest stays. It brought out a gap: what [end] holds when
  [start] changes.
- Same-name extension: deleting an account deletes its bookings in
  two lines, without accounts knowing bookings.
- Liveness: the nightly job is late-tolerant by construction.
- Privacy is in the operation (busy slots), so it holds for any caller.
