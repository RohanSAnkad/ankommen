# Traceability matrix: requirement → test → result

All tests are in `tests/` and run in CI on every push (43 tests, result: passing).

| Requirement | Test(s) | Level |
|---|---|---|
| US01 sign-up and login | `test_signup_logs_in_and_asks_for_profile`, `test_signup_rejects_duplicate_email`, `test_login_with_email`, `test_pages_need_login` | Integration |
| US02 profile | `test_profile_creation_redirects_to_dashboard`, `test_profile_rejects_move_in_before_arrival`, `test_eu_profile_drops_non_eu_fields`, `test_without_profile_dashboard_redirects_to_profile` | Integration |
| US03 applicable steps | `TestRules` (3 tests), `test_roadmap_shows_only_applicable_steps`, `test_every_profile_gets_a_non_empty_ordered_roadmap` | Unit, integration |
| US04 order and blocking | `test_dependencies_come_first`, `test_independent_steps_keep_position_order`, `test_dependency_on_missing_step_is_ignored`, `test_blocked_until_dependency_done`, `test_roadmap_marks_blocked_steps`, `test_blocked_step_cannot_be_marked_done` | Unit, integration |
| US05 deadlines | `test_anmeldung_deadline_is_move_in_plus_14_days`, `test_negative_offset_before_visa_expiry`, `test_no_deadline_without_anchor_date`, `test_overdue_and_due_soon_and_done`, `test_open_when_deadline_far_away`, `test_legal_kind_is_reported_only_with_a_date`, `test_anmeldung_is_a_legal_14_day_deadline` | Unit, acceptance |
| US06 step details | `test_step_detail_shows_source_documents_and_cost`, `test_public_step_list` | Integration |
| US07 progress | `test_mark_step_done_and_undo`, `test_step_outside_roadmap_cannot_be_marked`, `test_htmx_toggle_returns_fragment`, `test_toggle_document` | Integration |
| US08 dashboard | `test_dashboard_lists_next_actions_and_dates` | Integration |
| US09 calendar | `test_calendar_export` (dates, RFC 5545 line length) | Integration |
| US10 profile change | `test_profile_change_recalculates_and_keeps_progress` | Acceptance |
| US11 admin content | `test_seed_is_idempotent_and_keeps_document_ticks`, `test_catalogue_has_no_dependency_cycle`, `test_cycle_is_detected` | Integration, unit |
| US12 delete account | `test_delete_account_removes_all_data` | Integration |
| NF3 security | CI step "Django deployment checks" (`check --deploy --fail-level WARNING`) | System |
| NF4 privacy | `test_delete_account_removes_all_data`, `test_eu_profile_drops_non_eu_fields` | Integration |
| NF5 content | `test_at_least_twelve_steps_with_sources` | Integration |
| NF6 maintainability | CI: ruff, `--cov-fail-under=80`, domain coverage gate | System |
| NF7 portability | CI job `docker-compose-e2e` (build, start, smoke test, demo login, .ics) | System |
| Operations | `test_health_endpoint`, `test_demo_user_command`, `test_home_redirects_logged_in_user` | Integration |
