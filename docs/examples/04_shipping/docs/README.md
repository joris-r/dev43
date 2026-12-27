# Shipping quote: index

A carrier's website and its counter staff ask for the price and the
delivery time of a shipment from France: a letter, a box or a tube,
to a country, by standard or express service.

Non-goals:
- Booking a shipment, paying, tracking.
- Insurance, customs duties.
- Prices that change without a release: the prices are part of the
  specification.

Depends on:
- [/common](common/README.md): how the software is built and tested.

Documents:
- [technical.md](technical.md): where its operations run.
- [security.md](security.md): threat model.
- [model.md](model.md): parcels, countries, prices.
- [operations.md](operations.md): the quote.
- [api-http.md](api-http.md): the HTTP endpoint, for the website.
- [api-cli.md](api-cli.md): the command line, for the counter staff.
- [scenarios.md](scenarios.md): end-to-end scenarios.
