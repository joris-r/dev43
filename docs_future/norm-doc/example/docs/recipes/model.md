# Recipes: model

## State

Meaning:
- Everything the domain stores.

Fields:
- `recipes: set of /recipes/model/recipe`, the recipes kept.

Invariants:
- [unique-id] No two recipes have the same id.
- [unique-title] No two recipes have the same title, ignoring case.

## Recipe

Meaning:
- A dish the cook keeps.

Fields:
- `id: integer`, chosen by the software.
- `title: string`, its name.
  - [title] Not empty, with no space at either end.
- `course: /recipes/model/course`, when it is served.

## Course

Meaning:
- When a dish is served in a meal.

Values:
1. `starter`
2. `main`
3. `dessert`
