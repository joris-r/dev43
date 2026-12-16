# Recipe box: operations

Statements:
- JSON in and out; a recipe reads `{"id": 1, "title": "Soup"}`.

All operations:
- [origin] A request whose `Origin`, when present, is not
  `http://127.0.0.1:8000`: refused, 403, `Forbidden.`
- [malformed] Any other request whose body is not JSON, or with an
  input missing or not of its type: refused, 400,
  `Malformed request.`
- [refused] A refused operation changes nothing and answers
  `{"error": "<message>"}`.
