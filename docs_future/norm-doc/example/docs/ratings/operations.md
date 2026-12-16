# Ratings: operations

Initial state:
- [empty] No recipe is rated.

## Rate recipe

HTTP:
- `PUT /recipes/<id>/rating` with `{"stars": 4}`

Inputs:
- `id: integer`
- `stars: integer`

Cases:
1. [known] /recipes/operations/known applies.
2. [range] Stars not from 1 to 5: refused, 400, `Stars from 1 to 5.`
3. [rated] Otherwise: the rating of the recipe is `stars`, rated
   today.

Then:
- [answer] After no refusal: answers 200 with the rating.

## Delete recipe

Extends:
- /recipes/operations/delete-recipe

Cases:
- [unrated] A recipe has this id: its rating, if any, is removed.
- [other] Any other id: nothing changes.

## Migrate stars

Purpose:
- Brings ratings from 1 to 10 stars to 1 to 5.

Trigger:
- Once, at the first start of the version with 1 to 5 stars.

Cases:
- [halved] Always: the stars of each rating become half, rounded
  up.
