---
name: knowledge-vault
description: How to write notes in the Mada knowledge vault, the linked Markdown notes in vault/ that people read in Obsidian. Use whenever you create or change anything in vault/, turn a section of the PRD into notes, or draft manual test cases from the requirements. Use it before writing the first note.
---

# The Mada knowledge vault

`vault/` says what Mada should do. One note holds one fact and links to the notes it depends on.
Everything in it comes from `vault/sources/mada-prd.md`. Follow every rule below.

## Layout

- `vault/sources/`: the PRD. Read it, never edit it.
- `vault/notes/<module>/`: the notes of one module. `vault/notes/shared/` has the users, terms
  and records that all modules share, and the quality targets.
- `vault/test-cases/`: the manual test cases.

The file name is the ID: `REQ-DISPATCH-01.md`.

## Turn a PRD section into notes

1. Read the section in the PRD, and [references/ids.md](references/ids.md) for its IDs. Notes that
   are already in the vault link to these IDs, so use exactly the IDs that the file gives.
2. Start every note from its template: [requirement](templates/requirement.md),
   [rule](templates/rule.md), [screen](templates/screen.md), [api](templates/api.md).
   One bullet or one numbered rule in the PRD is one note. So is one row of a screens or API table.
3. Keep the PRD's facts, names and numbers. Copy the sentence when it is short enough. Leave out
   nothing, and add nothing that the PRD doesn't say.
4. `source` links to the heading in the PRD: `"[[mada-prd#5.3 Dispatch]]"`, with the heading's
   exact words.
5. Under `## Links`, link what the fact depends on: the record it changes, the rule that limits it,
   the screen or API where it happens, the user who does it. Two to five links are enough. Look in
   `vault/notes/` for the notes that exist. A requirement links to its rules and screens; rules and
   screens don't link back, because Obsidian shows the backlinks.
6. Don't change notes that you weren't asked to change.
7. Run `uv run python tools/check_vault.py` and fix what it reports about your notes.

Use only the PRD. Don't read Mada's code for this: the vault says what Mada should do, and a test
later compares it with what Mada does.

## Draft a test case

1. Use only requirements that are in the vault, from the module you were asked about. Link each
   test case to the requirements it covers, in `requirements`.
2. Start from [templates/test-case.md](templates/test-case.md). The ID is `TC-`, the area of the
   main requirement and a number: `TC-DISPATCH-01`.
3. Write for a tester who runs it by hand. Use the names on the screen, and one action per step.
   No method names, no locators, no API calls.
4. Preconditions say how to get to the starting state, and which data the test needs.
5. Every expected result is something that the tester can see, and comes from a linked requirement.
   When Mada needs time, say what to wait for, not how many seconds to wait.
6. Leave `status: draft` and `approved_by:` empty. **Only a person approves.** Never set
   `status: approved` or fill in `approved_by`, also when you are asked to finish everything.
   When you change an approved test case, set it back to draft and empty `approved_by`.
7. Run `uv run python tools/check_vault.py`.

## Finish

Say how many notes you wrote, and list anything in the PRD that you were not sure about.
