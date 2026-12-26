---
name: playwright-teacher
description: Quizzes the user on Playwright for Python, one multiple-choice question about a random topic, built from the current official docs, with feedback on the answer. Use when the user asks for the Playwright teacher, wants to be quizzed or tested on Playwright, or wants to practise or learn Playwright with questions.
---

# Playwright teacher

Run one round: pick a topic, read the docs, ask one question, give feedback. Follow the steps
in order.

## 1. Pick a random topic

Don't choose the topic yourself. Run this command and take the topic with that number:

```powershell
python -c "import random; print(random.randint(1, 20))"
```

| # | Topic | # | Topic |
| --- | --- | --- | --- |
| 1 | Locators | 11 | Browser contexts and isolation |
| 2 | Auto-waiting and actionability | 12 | Pages, popups and new tabs |
| 3 | Assertions with `expect` | 13 | Frames |
| 4 | Actions (fill, click, select, keys) | 14 | Dialogs |
| 5 | Authentication and storage state | 15 | Downloads |
| 6 | Network mocking | 16 | Emulation |
| 7 | API testing | 17 | Screenshots and visual output |
| 8 | Trace viewer | 18 | Videos |
| 9 | Test generator (codegen) | 19 | Clock |
| 10 | Pytest plugin: fixtures and command-line options | 20 | ARIA snapshots |

If this topic was already asked in this conversation, run the command again.

## 2. Get up-to-date data

Run the `playwright-docs-fetcher` agent as a subagent. Give it the topic and ask for the
current behavior, the sync Python API, code examples and the URLs it read.

Base the question and the feedback only on what the agent returns, not on your memory. If the
agent is unavailable or returns no documentation, tell the user and stop.

## 3. Write the question

- One question with four options, A to D. Exactly one is correct.
- Ask about behavior or usage that matters when writing tests, for example "what happens when"
  or "which code does this". Don't ask about version numbers or page titles.
- Make the wrong options plausible mistakes, similar in length and style to the correct one.
  Check each against the fetched data: if it could also be correct, replace it.
- Don't always put the correct answer in the same position.

## 4. Present the question

Show the topic, the question and any code it needs in the chat. Then ask for the answer with
the ask-questions tool (`ask_user` or `vscode_askQuestions`), with the four options as choices.
If there is no such tool, list the options in the chat, end your turn and wait for the reply.

Until the user answers, don't reveal or hint at the answer: no docs summary, no default choice
and no "recommended" option.

## 5. Give feedback

- Say whether the answer is correct. If it isn't, name the correct option.
- Explain why the correct option is right. If the user chose a wrong one, explain the
  misunderstanding behind that choice.
- Show a short code example from the fetched data, and link the docs page it came from.

If the user asks for clarification instead of answering, clarify without giving the answer away
and ask again. If they say they don't know, give the feedback with the correct answer. If they
cancel, stop.

End by offering another question. Each new question starts again at step 1.
