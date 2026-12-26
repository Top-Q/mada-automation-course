---
name: page-objects
description: How to write Playwright page objects and the UI tests that use them in this project. Use whenever you create or change anything in pages/ or tests/ui/, write a pytest-playwright test, or turn recorded or generated Playwright code into page objects. Use it before writing the first line, also when another skill (playwright-cli, OpenSpec apply) produces the test.
---

# Page objects for pytest-playwright

UI tests drive the app only through page objects in `pages/`. A test reads like the
scenario; the page objects know the locators. Follow every rule below.

## Layout

- One class per page or dialog, one module per class: `pages/<name>_page.py` or
  `pages/<name>_dialog.py`. A repeated part of a page that the test addresses one at a time
  (a card, a table row) gets its own class too.
- `pages/__init__.py` re-exports every class, so tests write `from pages import LoginPage`.
- `pytest.ini` has `pythonpath = .`, so `pages` is importable from tests.

## Rules for page objects

1. **One method per element.** Each element the test uses gets one method, named after the
   element: `username(...)`, `password(...)`, `remember_me()`, `sign_in()`. No combined
   methods such as `login(user, password)` or `fill_form(...)`.
2. **Locators are private, typed attributes created in `__init__`.** For example
   `self._sign_in: Locator = ...`. Methods use them; tests never see them. The only exception
   is a locator a test needs for a final `expect` (for example a card that must disappear):
   expose that one as a public attribute and say why in the class docstring.
3. **Every locator has `.describe("...")`**, a short human name such as
   `"Sign in button"`. It shows in traces. For a part found by a value, put the value in the
   description: `f"order row '{order_id}'"`.
4. **Find elements the way a user does.** Prefer, in this order: `get_by_role(..., name=...)`,
   `get_by_label(...)`, `get_by_text(...)`, then `get_by_test_id(...)` only for test ids
   that never change. Never use a test id or text that contains a generated id, a position
   (`first`, `last`, `nth`) to pick a specific item, or CSS classes. Scope to a dialog or
   container first, then look inside it.
5. **A page object never calls another page object.** It does not use another page object's
   methods and does not chain steps across pages. Combining steps is the test's job.
6. **Navigation returns the next page object.** When an action opens another page or dialog,
   or closes a dialog and returns to the page, the method returns the page object that is now
   in front, constructed with the same `Page`. Actions that stay on the same page return `None`.
   `open()` navigates and returns `self`.
7. **Type hints everywhere:** parameters, returns, attributes (`Page`, `Locator`), and
   `Literal` for fixed choices such as a select's option values. The code passes
   `mypy --strict`.
8. **No waiting code.** Playwright actions auto-wait. No `time.sleep` and no
   `wait_for_timeout`.
9. **Import cycles:** when two page objects return each other, import the other class under
   `if TYPE_CHECKING:` for the hint, and again inside the method that constructs it.

## Rules for tests

- Tests contain **no locators**. They call page-object methods, keep the returned page
  objects in typed variables, and assert with `expect(...)`.
- Structure the test with `# Given`, `# When`, `# Then` comments (`# And` for more steps).
  Each comment sits above the lines it describes.
- Reset the app's state in the Given step, if the app offers a reset.

## Example

A made-up sign-in page, to show the shape. Not part of this project.

```python
# pages/login_page.py
from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

if TYPE_CHECKING:
    from pages.home_page import HomePage


class LoginPage:
    """The sign-in page."""

    URL: str = "http://localhost:8000/login"

    def __init__(self, page: Page) -> None:
        self._page: Page = page
        form: Locator = page.get_by_role("form", name="Sign in").describe("Sign in form")
        self._username: Locator = form.get_by_label("Username").describe("Username field")
        self._password: Locator = form.get_by_label("Password").describe("Password field")
        self._sign_in: Locator = form.get_by_role("button", name="Sign in").describe(
            "Sign in button"
        )

    def open(self) -> LoginPage:
        self._page.goto(self.URL)
        return self

    def username(self, username: str) -> None:
        self._username.fill(username)

    def password(self, password: str) -> None:
        self._password.fill(password)

    def sign_in(self) -> HomePage:
        """Click Sign in. The home page opens."""
        from pages.home_page import HomePage

        self._sign_in.click()
        return HomePage(self._page)
```

```python
# tests/ui/test_sign_in.py
from playwright.sync_api import Page, expect

from pages import HomePage, LoginPage


def test_sign_in(page: Page) -> None:
    # Given the sign-in page is open
    login: LoginPage = LoginPage(page).open()

    # When the user signs in
    login.username("alice")
    login.password("secret")
    home: HomePage = login.sign_in()

    # Then the home page greets them
    expect(home.greeting).to_have_text("Welcome, alice")
```

## Before you finish

- [ ] Every element the test touches has its own method in a page object.
- [ ] No page object calls another; navigation methods return the next page object.
- [ ] Every locator is typed, private (or documented as public) and has `.describe(...)`.
- [ ] No generated ids, positions or CSS classes in locators.
- [ ] The test has no locators, uses Given/When/Then comments, and waits only through `expect`.
- [ ] `uv run pytest` passes twice in a row.
