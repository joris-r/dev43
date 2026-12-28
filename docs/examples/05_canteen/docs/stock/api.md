# Stock: api

Part:
- /common/technical/stock

## Restock

Call:
- `POST /products/<product>/restock` with `{"quantity": 20}`

Runs:
- /stock/operations/restock

Answers:
- [added], [restocked] 204.

## Reserve

Runs:
- /stock/operations/reserve

## Release

Runs:
- /stock/operations/release
