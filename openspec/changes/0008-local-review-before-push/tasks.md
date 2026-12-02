# 0008: Tasks

One pull request (`.claude/rules/one-pr-per-spec.md`). Each task is named by the test that
proves it. Tests are in `tests/test_self_review.py` unless a file is named.

- [x] **1. The record.** `scripts/self_review.py` with `init`, `record`, `render`, `status`.
      Test: `::test_clean_review_records_pass_and_status_allows_the_commit`,
      `::test_must_fix_finding_or_failed_check_records_fail`,
      `::test_a_check_left_unknown_records_fail_even_with_a_note`,
      `::test_malformed_review_files_fail_with_a_message`,
      `::test_accept_needs_the_accepted_field_set_in_the_review`,
      `::test_commit_after_the_review_makes_it_stale`,
      `::test_every_check_needs_an_answer_and_validation_a_result`,
      `::test_init_writes_a_blank_review_that_cannot_pass_as_is`,
      `::test_render_prints_the_marker_checks_findings_and_fixes`.
- [x] **2. The push gate.** `scripts/pre_push_gate.sh`, wired in `.pre-commit-config.yaml`.
      Test: `::test_push_gate_needs_a_review_of_the_pushed_commit`,
      `::test_push_gate_needs_an_issue_number_in_the_branch_name`,
      `::test_push_gate_skips_when_nothing_is_being_pushed`,
      `::test_push_gate_reads_the_local_branch_when_pre_commit_gives_no_commit`,
      `tests/test_hooks.py::test_hook_inventory_matches_design`.
- [x] **3. Agent hooks, Claude and Codex.** `pr-preflight-gate.sh`, `branch-issue-link.sh`.
      Test: `::test_agent_hook_blocks_push_and_pr_until_the_review_is_recorded`,
      `::test_agent_hook_blocks_a_new_branch_without_an_issue_number`,
      `::test_codex_and_claude_run_the_same_pull_request_hooks`.
- [x] **4. PR gate 6.** Test: `tests/test_pr_gates.py::test_body_without_a_self_review_section_fails`,
      `::test_a_failed_self_review_does_not_pass_the_gate`,
      `::test_accepted_self_review_label_and_bots_pass_the_gate`.
- [x] **5. Templates, skill, rules and docs.**
      Test: `::test_pull_request_and_review_templates_are_present`, `make harness`.
- [ ] **6. After merge.** Create the `skip-self-review` label; confirm `PR gates` is still the
      required check; add the Self-review section or the label to pull requests already open.
