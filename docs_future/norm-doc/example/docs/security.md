# Recipe box: security

Assets:
- The recipes and ratings of the cook.

## Browser to server

Actors:
- A page of another site, open in the cook's browser.

Threats:
- [forged] It sends a request that deletes or changes a recipe.
  - Mitigated: the server refuses a request of another origin.
    - /operations/origin
- [flood] It sends many requests that fill the disk.
  - Accepted: it fills the cook's free disk space; they delete
    `recipes.db`.
