# Scenarios

## First day

The user has never used the tool.

1. They add "buy milk", then "call Ann".
2. They list: both appear, as 1 and 2, not done.
3. They call Ann and run `todo done 2`.
4. They list again: "call Ann" is marked done.

## Cleaning up

The list holds 1 "buy milk" (done) and 2 "call Ann".

1. The user removes 1.
2. They list: "call Ann" is now task 1.
