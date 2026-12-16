# Ratings: model

## State

Meaning:
- Everything the domain stores.

Fields:
- `ratings: map from /recipes/model/recipe to /ratings/model/rating`,
  the rating of each rated recipe.

Invariants:
- [recipe] Every rated recipe is in /recipes/model/state.

## Rating

Meaning:
- The stars the cook gives a recipe.

Fields:
- `stars: integer`
  - [range] From 1 to 5.
- `rated: date`, the day of the last change.

Definitions:
- Favourite: a recipe whose rating has 5 stars.
