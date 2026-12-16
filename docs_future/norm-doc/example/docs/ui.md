# Recipe box: UI

All elements:
- [current] The page shows the recipes as stored: it runs
  /recipes/operations/list-recipes when opened, and after each
  operation it runs.

## Recipes page

Route:
- `/`

Reads:
- /recipes/operations/list-recipes

Shows:
1. [banner] The Error banner.
2. [cards] The recipes, by title, each a Recipe card; none stored:
   the text /contents/empty-list.
3. [add] The Add form.

## Error banner

Shows:
- [hidden] Page opened, or an operation succeeds: hidden.
- [message] An operation is refused: its message.
- [unreachable] An operation gets no answer: `Server unreachable.`

## Recipe card

Shows:
1. [title] Its title.
2. [stars] The Stars of the recipe.
3. [delete] A [Delete] button.

Actions:
- [delete-click] Clicking [Delete] runs
  /recipes/operations/delete-recipe with its id.
  - [deleted] Accepted: the card is gone.

## Add form

Shows:
1. [field] A text field, empty when the page opens.
2. [course] A choice of the course, `main` when the page opens.
3. [add] An [Add] button.

Actions:
- [submit] Clicking [Add], or Enter in the field, runs
  /recipes/operations/add-recipe with the typed text and the
  chosen course.
  - [added] Accepted: the field is emptied.
  - [kept] Refused: the field keeps its text.
