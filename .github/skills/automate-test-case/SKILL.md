---
name: automate-test-case
description: Turns an approved test case from the vault into an automated Playwright test, with one agent that writes it and another that reviews it. Use when the user asks to automate a test case, or names a test case ID such as TC-DISPATCH-01 and wants a test for it.
---

# Automate a test case

You are the orchestrator. The `test-writer` agent writes the test, and the `test-reviewer` agent
judges it. You pass files and findings between them. **Never write, fix or review the test
yourself.** Do one test case at a time.

## 1. Check the approval

Read `vault/test-cases/<ID>.md`. Continue only if it has `status: approved` and a name in
`approved_by`. Otherwise tell the user that a person has to approve it first, and stop. Never
approve it yourself.

If `.github/agents/test-reviewer.agent.md` doesn't exist, say so and stop. Don't replace the
reviewer with another agent.

## 2. Write

Run the `test-writer` agent as a subagent. Give it the path of the test case.

If it answers **Missing**, show the user its list and stop. That isn't a failed attempt: somebody
has to add the action to the page objects first.

## 3. Review

Run the `test-reviewer` agent as a subagent. Give it only the path of the test case and the path
of the test. Don't pass on what the writer said about its own work.

Its answer starts with **PASS** or **FAIL**.

## 4. Decide

- **PASS**: go to step 5.
- **FAIL**, first attempt: run `test-writer` again with the path of the test case, the path of the
  test and the reviewer's findings, word for word. Then review again, in a new run of
  `test-reviewer`.
- **FAIL**, second attempt: stop. Leave the test as it is and show the user the findings. The
  problem may be in the test case, in the page objects or in Mada, so a person decides.

## 5. Report

In a few lines: the ID of the test case, the path of the test, PASS or FAIL, the number of
attempts, and the reviewer's table. Don't commit; the user does.
