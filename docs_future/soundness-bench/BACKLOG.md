# Soundness bench

A cheap test bench of `dev43:soundness`, archived until we take it
back. It replaces a `claude plugin eval` suite (6 cases × 3 runs),
too costly to run.

- `project/docs/`: a small clean specification, a tool library. It is
  the clean case: soundness on it reports no finding.
- `project/docs_future/<check>/`: one mutant per check, `1.patch`
  planting one defect, its `BACKLOG.md` giving the finding expected.

## Run

By hand, one check at a time, in a copy of `project/` made a git
repository: `/dev43:open <check>`, run `dev43:soundness` on the whole
of `docs/`, compare its report with the expected finding, then
`/dev43:save`.

> UNSURE: `/dev43:open` needs a git repository, hence the copy;
> `check.py render <check>` in that copy works too.

## To resume

- A test that the base and each mutant pass `check.py spec`, so the
  bench tests the soundness check and never the form. The archived
  eval suite had one (`tests/test_evals.py`, removed with it).
- Mutants for more checks, e.g. a function that is not total or not
  well-defined.
  > UNSURE: duplicates the last line of the plugin's BACKLOG.md.
