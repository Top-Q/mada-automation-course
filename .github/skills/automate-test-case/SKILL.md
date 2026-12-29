---
name: automate-test-case
description: Turns an approved test case from the vault into a reviewed Playwright test, by running three agents - one writes the test, one fills the gaps in the page objects, and one reviews. Use when the user asks to automate a test case, or names a test case ID such as TC-DISPATCH-03 and wants a test for it.
---

# Automate a test case

You are the orchestrator. Three agents do the work, and you pass files and findings between them.
**Never write, fix or review anything yourself.** Do one test case at a time, and run the agents one
after the other.

| Agent | Its job | It returns |
| --- | --- | --- |
| `test-creator` | Writes the test with the page objects that exist | The path of the test, and a list of gaps |
| `gap-filler` | Adds what is missing to the page objects | The new actions |
| `test-reviewer` | Compares the test with the test case, and runs it | PASS or FAIL, with findings |

## 1. Check the approval

Read `vault/test-cases/<ID>.md`. Continue only if it has `status: approved` and a name in
`approved_by`. Otherwise tell the user that a person has to approve it first, and stop. Never
approve it yourself.

## 2. Create

Run `test-creator` with the path of the test case.

## 3. Fill the gaps

If `test-creator` reported gaps, run `gap-filler` with the list, word for word. Then run
`test-creator` again with the path of the test case, the path of the test and the new actions, so
that it closes the gaps in the test.

Do this at most twice. If there are still gaps, or `gap-filler` says that Mada doesn't offer
something, stop and show the user what is missing.

## 4. Review

Run `test-reviewer` with only the path of the test case and the path of the test. Don't pass on what
the other agents said about their work.

- **PASS**: go to step 5.
- **FAIL**, first time: send the findings, word for word, to the agent that can fix them:
  `gap-filler` when they are about a page object, `test-creator` when they are about the test. Then
  review again, in a new run of `test-reviewer`.
- **FAIL**, second time: stop, and show the user the findings. The problem may be in the test case or
  in Mada, so a person decides.

## 5. Report

In a few lines: the ID of the test case, the path of the test, the gaps that were filled, the number
of reviews, and the reviewer's table. Don't commit; the user does.
