# Shed: outbound

Statements:
- [!delivery] Sends are delivered at most once.

## Reminder email

After:
- /operations/remind/listed

Request:
- [message] One email per tool of `overdue`, to its borrower's email,
  text /contents/reminder-email, showing the tool's name and its due
  date.

Answers:
- [sent] An answer 2xx from the mail service.

Failure:
- [failed] Any other answer, or none within 10 s: dropped.
