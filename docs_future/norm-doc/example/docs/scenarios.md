# Recipe box: scenarios

## Rate a new recipe

Start:
- No recipe stored.

Steps:
1. The page shows the Empty list text.
2. The cook types "Soup" and clicks [Add].
3. The page shows the Recipe card "Soup", with five empty stars.
4. The cook clicks the fourth star.
5. The card shows four full stars.

## Forged delete

Threat:
- /security/browser-to-server/forged

Start:
- The recipe "Soup" is stored, with id 1.
- The cook has a page of another site open, the attacker.

Steps:
1. The attacker sends `DELETE /recipes/1` with
   `Origin: http://evil.example`.
2. The server answers 403, `Forbidden.`
3. The recipe "Soup" is still stored.
