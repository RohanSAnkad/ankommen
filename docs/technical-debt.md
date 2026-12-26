# Technical debt and known limitations (release 1.0)

| ID | Item | Impact | Possible fix |
|---|---|---|---|
| TD1 | English user interface only (US13 "Could" not done). Step texts are not translated. | German-speaking or non-English users get less benefit. | Django i18n with `gettext`; translated fields for step content. |
| TD2 | The driving-licence deadline counts six months from the **move-in date**, while the law counts from the registration of the main residence. | The date can be a few days early (safe side, but not exact). | Store the actual Anmeldung date when the user marks the step as done and use it as an anchor. |
| TD3 | Content is maintained by hand; changes on official pages are not detected automatically. | Content may become outdated between checks (risk R1). | Scheduled job that checks source pages for changes and flags steps whose "last verified" date is older than 6 months. |
| TD4 | No email reminders (US14) and no password-reset email, because no mail server is configured. | Users must open the app to see due dates; a forgotten password needs the admin. | Add an email provider (SMTP) and Django's password-reset views; reminders via a scheduled command. |
| TD5 | Database on Neon's free plan, no separate backups. | Beyond Neon's short restore window, lost data cannot be recovered. | Scheduled `pg_dump` to external storage. |
| TD6 | The roadmap is computed on every request (14 steps, a few queries). | Fine for the current size; would need caching for thousands of steps. | Cache the ordered catalogue per catalogue version. |
| TD7 | The load test (`scripts/load_test.py`) and the usability test (NF1) run manually, not in CI. | Performance or usability regressions are noticed late. | Run the load test in the CI end-to-end job and add Playwright browser tests. |
| TD8 | Only Berlin is supported. | Not usable in other cities. | The domain layer is city-independent; a `city` field on steps and profiles would be enough. |
| TD9 | The free web service sleeps after 15 minutes without visitors. | The first visit after a break waits about a minute. | Paid Render instance. |
