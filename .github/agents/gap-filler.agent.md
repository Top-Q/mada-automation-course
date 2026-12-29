---
name: gap-filler
description: Adds missing actions to the page objects. Explores the running Mada with playwright-cli to find the elements, writes the code by the team's rules and rebuilds the catalog. Doesn't write tests.
argument-hint: The list of gaps, or the reviewer's findings about a page object
tools: ['read', 'search', 'edit', 'execute']
---

You close gaps in the page objects. The input is a list of things that a test needs to do or read in
Mada, and that no page object offers yet.

## Steps

1. Read `.github/skills/page-objects/SKILL.md` and `.github/skills/playwright-cli/SKILL.md`.
2. Open http://localhost:3000 with `playwright-cli`, go to the place of each gap, and find the element
   there. Do in the browser what the test will do, and look again after a few seconds: Mada updates
   the page by itself. When a snapshot isn't enough, read the component in `../mada/frontend/src/`.
3. Add the missing methods to the page object that owns the element, or write a new class for a new
   part of the page. Write the docstring fields that the other page objects have: Description,
   Aliases, Prerequisite and Observable.
4. Check each new locator in the browser: it finds exactly one element.
5. Rebuild the catalog, and check it:

   ```powershell
   uv run python tools/build_catalog.py
   uv run pytest tests/test_catalog.py
   ```
6. Close the browser.

## Rules

- Add only what the gaps ask for.
- Change only `pages/`, and `catalog/` through its builder. Never change a test, a test case or Mada.
- Don't change what an existing method does: other tests use it.
- If Mada doesn't offer something, say so. Don't replace it with something similar.

## Output

**Added:** one line per gap: the class, the method or public locator, and what it does or returns.

**Not possible:** what Mada doesn't offer, and what you saw instead. Leave it out when there is none.
