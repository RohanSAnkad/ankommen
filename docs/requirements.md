# Requirements (release 1.0, updated in the development phase)

Status: **Done** = implemented and covered by automated tests. Changes since the conception phase are
marked *(changed)* or *(new)* with the reason.

## Functional requirements (user stories)

| ID | User story | Priority | Status |
|---|---|---|---|
| US01 | As a newcomer I want to sign up and log in, so that my roadmap and progress are saved. | Must | Done |
| US02 | As a newcomer I want to enter my arrival and move-in date, citizenship and purpose of stay, so that the app knows my situation. | Must | Done |
| US03 | As a newcomer I want to see only the steps that apply to me, so that I don't waste time on irrelevant ones. | Must | Done |
| US04 | As a newcomer I want the steps in the order they depend on each other, with blocked steps marked, so that I never start a step too early. | Must | Done |
| US05 | As a newcomer I want a deadline for each step and a warning when one is overdue, so that I don't miss legal deadlines. | Must | Done |
| US06 | As a newcomer I want each step's authority, documents, costs and official source, so that I arrive prepared. | Must | Done |
| US07 | As a newcomer I want to tick off documents and steps, so that I can see my progress. | Must | Done |
| US08 | As a newcomer I want a dashboard with next actions and upcoming deadlines. | Should | Done |
| US09 | As a newcomer I want to export my deadlines to my calendar (.ics). | Should | Done |
| US10 | As a newcomer I want to edit my profile; the roadmap recalculates and keeps my progress. | Should | Done |
| US11 | As an admin I want to manage steps, rules, dependencies, documents and sources. | Must | Done |
| US12 | As a newcomer I want to delete my account and all my data. | Should | Done |
| US13 | German user interface in addition to English. | Could | Not done (technical debt TD1) |
| US14 | Email reminders before deadlines. | Won't (1.0) | Not planned |

### Refinements made during development

| Change | Reason |
|---|---|
| *(changed)* US02 asks for the **arrival date** as well as the move-in date, and **move-in is optional**. | Some deadlines count from arrival (health insurance, bank); many newcomers have no flat in the first weeks. |
| *(changed)* US02 has two optional facts for non-EU users: **blocked account** and **foreign driving licence**. | They decide whether the "blocked account payout" and "driving licence exchange" steps apply. |
| *(new)* Steps on which another step depends cannot be skipped: a **blocked step cannot be marked as done** (HTTP 409). | Keeps progress consistent with the dependency order (US04). |
| *(new)* Every step shows a **"last verified" date** and a deadline note. | Risk R1 (procedures change) and NF5. |
| *(changed)* Deadlines without a legal basis are shown as **"recommended"**; the residence permit date is six weeks before the visa ends. | The LEA gives no latest filing date, only "apply in time". |
| *(new)* The admin is warned when saved dependencies form a **cycle**, and users get a friendly error page instead of a crash. | Risk R6. |
| *(new)* A **demo account** is created from environment variables on start. | Reviewers can see a filled roadmap immediately. |

### Acceptance criteria (Given / When / Then), excerpt

**US04: order and blocking**
- Given a roadmap with "Anmeldung", which depends on "Wohnungsgeberbestätigung" and "Book an appointment",
  when the roadmap is shown, then both come before the Anmeldung and the Anmeldung says "Waiting for earlier steps".
- Given a blocked step, when the user tries to mark it as done, then the app refuses (HTTP 409).

**US05: deadlines**
- Given a move-in date of 1 March, when the roadmap is generated, then the Anmeldung is due on 15 March (legal).
- Given today is after a step's due date and the step is open, then it shows "Overdue" in text and colour.
- Given a deadline within seven days, then the step shows "Due soon".
- Given a step without a legal deadline, then its date is marked "recommended".

**US10: profile change**
- Given a non-EU student who finished "Open a bank account", when the purpose changes to work, then the roadmap
  shows the employment permit instead of the study permit and the bank account is still done.

The full list with the test that checks each criterion is in [traceability.md](traceability.md).

## Non-functional requirements

| ID | Quality | Requirement | Verification | Result |
|---|---|---|---|---|
| NF1 | Usability | First-time user reaches the roadmap without help in under 3 minutes | Usability test, 3 users | Planned for the final phase |
| NF2 | Performance | 95% of page requests answered in under 500 ms | `scripts/load_test.py`, 20 concurrent logged-in users, 1,000 requests | Passing locally on the production configuration (Gunicorn, PostgreSQL, 2 CPU cores): p95 126 ms, median 97 ms, 0 errors; not yet repeated on Render |
| NF3 | Security | HTTPS only, hashed passwords, CSRF protection, secure cookies, security headers | `manage.py check --deploy` in CI | Passing |
| NF4 | Privacy (GDPR) | Only data needed for the roadmap; no ID numbers; full deletion | Data model review, deletion test | Passing |
| NF5 | Correctness of content | Every step has an official source link and a "last verified" date | Automated test over seed data | Passing |
| NF6 | Maintainability | Layered modules, ruff clean, domain coverage of at least 80% | CI | Passing (domain 100%, total 95%) |
| NF7 | Portability | One `docker compose up` locally and on a server | CI end-to-end job | Passing |
| NF8 | Accessibility | Responsive from 360 px; WCAG 2.1 AA contrast; status in words, not colour only | Manual check, Lighthouse | Passing in manual check |
