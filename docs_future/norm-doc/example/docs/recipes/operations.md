# Recipes: operations

Shared rules:
- [known] An `id` no recipe has: refused, 404, `No recipe <id>.`

Initial state:
- [empty] No recipe is stored.

## List recipes

HTTP:
- `GET /recipes`

Cases:
- [result] Always: answers 200 with all recipes, by title.

## Add recipe

HTTP:
- `POST /recipes` with `{"title": "Soup", "course": "starter"}`

Inputs:
- `title: string`
- `course: /recipes/model/course`

Cases:
1. [empty] Title empty once trimmed: refused, 400, `Title is empty.`
2. [taken] Another recipe has this title, ignoring case: refused,
   409, `Recipe <title> exists.`
3. [accepted] Otherwise:
   - a new recipe is stored: an id no recipe has, the trimmed
     title, the course;
   - answers 201 with the new recipe.

## Delete recipe

Purpose:
- Removes a recipe the cook no longer makes.

HTTP:
- `DELETE /recipes/<id>`

Inputs:
- `id: integer`

Cases:
- [known] /recipes/operations/known applies.
- [deleted] A recipe has this id:
  - it is no longer stored;
  - answers 204.
