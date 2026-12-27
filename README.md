# Mada automation — course project

The test automation project for **Mada**, the emergency dispatch command center, that you build
during the course *AI for Test Automation Teams*. Every lab adds to it, from a recorded UI test
to an agent pipeline that generates tests.

| Lab | What it adds |
| --- | --- |
| 1 | A Playwright teacher: a custom agent and a skill (outside the project code) |
| 2 | A recorded UI test, fixed, and its page objects in `pages/` |
| 3 | The OpenSpec spec, an API driver in `drivers/api/` and the API release gate |
| 4 | Dispatch end to end in the UI, set up through the API |
| 5 | The action catalog in `catalog/`, from docstrings (`tools/build_catalog.py`) |
| 6 | A knowledge vault with approved test cases |
| 7 | Two agents and a skill: one agent writes a test from an approved test case, the other judges it |

Fell behind? Each lab has a ready starting branch: `git switch -c labN origin/labN-start`.

## The system under test

Mada runs from the `mada` folder next to this one:

```powershell
cd ..\mada
docker compose up --build
```

The UI is at http://localhost:3000 and the API at http://localhost:3001. Do not edit anything in
`..\mada`. To reset Mada to its seed data:

```powershell
curl.exe -X POST http://localhost:3001/api/qa/reset
```

## Setup (once)

The Python project, with uv:

```powershell
uv sync                              # creates .venv from pyproject.toml and uv.lock
uv run playwright install chromium   # downloads the browser
```

Three command-line tools, with Node.js 22.20 or newer:

```powershell
npm install -g @playwright/cli@latest       # playwright-cli, for agents in the browser
npm install -g @fission-ai/openspec@latest  # OpenSpec; its skills call this CLI
npm install -g allure                       # the Allure 3 report (no Java needed)
```

## What is already here

| Path | What it is |
| --- | --- |
| `.github/skills/page-objects/` | The team's rules for page objects and UI tests |
| `.github/skills/openspec-*` | OpenSpec: `/openspec-explore`, `/openspec-propose`, `/openspec-apply-change`, `/openspec-archive-change` |
| `.github/skills/playwright-cli/` | How an agent drives the browser with playwright-cli |
| `openspec/config.yaml` | OpenSpec's settings; you add the context and rules in Lab 3 |
| `pytest.ini` | Headed runs, a video and a trace per test, Allure results |
| `allurerc.yaml` | Allure report settings |
| `tools/build_catalog.py` | Builds the action catalog in Lab 5 |
| `vault/` | What Mada should do: the PRD and the notes made from it. Open this folder in Obsidian. |
| `.github/skills/knowledge-vault/` | How an agent writes the notes and drafts test cases |
| `tools/check_vault.py` | Checks the links and the approvals in the vault |
| `.github/skills/automate-test-case/` | Turns an approved test case into a test: runs the writer, then the reviewer |
| `.github/agents/test-writer.agent.md` | Writes the test from the catalog. You write `test-reviewer` in Lab 7. |

Copilot reads the skills in `.github/skills/` in Agent mode. After pulling new skills, restart
VS Code once.

## Running tests and reports

```powershell
uv run pytest                            # all tests
allure generate --clean allure-results   # build the report into allure-report/
allure open                              # open it in the browser
```

To see what happened in one test, open its trace:

```powershell
uv run playwright show-trace test-results/<test-folder>/trace.zip
```
