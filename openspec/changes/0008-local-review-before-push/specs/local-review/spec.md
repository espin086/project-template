# local-review: spec delta (0008)

## ADDED Requirements

### Requirement: A self-review verdict is recorded for one commit

`scripts/self_review.py record` SHALL write a verdict for the reviewed commit under the git
directory, and `status` SHALL exit 0 only for a commit whose verdict is `pass` or `accepted`.

#### Scenario: A clean review is recorded as pass for the reviewed commit
- **WHEN** a review of `HEAD` has every check answered, no Must fix finding and no failed check
- **THEN** `record` SHALL write the verdict `pass` and exit 0
- **AND** `status` SHALL exit 0 for that commit

#### Scenario: A Must fix finding or a failed check blocks the record
- **WHEN** a review has a Must fix finding, or a check with status `fail`
- **THEN** `record` SHALL write the verdict `fail` and exit 1
- **AND** a review with only Should fix findings SHALL record `pass`

#### Scenario: A check nobody could do does not pass
- **WHEN** a check has the status `unknown`, with or without a note
- **THEN** `record` SHALL write the verdict `fail`
- **AND** `na` and `attention` with a note SHALL NOT block

#### Scenario: Only a person's acceptance records a review with a Must fix finding
- **WHEN** `record --accept` runs on a review that does not say `"accepted": true`
- **THEN** it SHALL exit 1 and record nothing
- **AND** with `"accepted": true` and `--accept` it SHALL record `accepted`

#### Scenario: A commit after the review makes it stale
- **WHEN** a commit is made after a review was recorded
- **THEN** `status` SHALL exit 1 for the new commit
- **AND** `record` SHALL refuse the old review file as stale

#### Scenario: An incomplete review cannot be recorded
- **WHEN** a review leaves out a check, gives a check that did not pass no note, lists no
  validation run, or is not in self mode
- **THEN** `record` SHALL exit 1 and name what is missing

#### Scenario: A malformed review file is refused with a message, not a traceback
- **WHEN** the review file is missing, is not JSON, is not an object, or holds lists of the wrong shape
- **THEN** `record` SHALL print a `FAIL` line and exit 1
- **AND** `--accept` SHALL be read as a flag wherever it appears

#### Scenario: The blank review lists every check and cannot pass as written
- **WHEN** `init` runs
- **THEN** it SHALL write a review file for `HEAD` inside the git directory with every check
- **AND** `record` SHALL refuse that file until it is filled in

#### Scenario: The rendered section carries the marker the PR gate reads
- **WHEN** `render` runs on a review that was recorded as passing
- **THEN** its first line SHALL be a `self-review:v1` marker with the commit and the verdict
- **AND** the output SHALL list every check, the open findings, what was fixed and the validation run
- **AND** it SHALL print the recorded verdict, refuse a review that was not recorded, and
  render a failed record with a marker that the PR gate does not accept

### Requirement: A branch is pushed only after a passing self-review

The git pre-push hook SHALL refuse a push whose branch name has no issue number or whose pushed
commit has no passing verdict.

#### Scenario: A push without a passing review of the pushed commit is refused
- **WHEN** a branch is pushed and the pushed commit has no passing verdict
- **THEN** the hook SHALL exit 1 and say how to review and record
- **AND** it SHALL exit 0 once that exact commit has one

#### Scenario: The first push to an empty remote is gated too
- **WHEN** a branch is pushed and pre-commit names the branch but no pushed commit
- **THEN** the hook SHALL check the tip of the local branch for a passing verdict

#### Scenario: A branch with no issue number is refused at push
- **WHEN** the pushed branch is `feat/retry`
- **THEN** the hook SHALL exit 1 and name the branch form
- **AND** `release/*` SHALL be exempt from the name check only and `main` SHALL be refused

#### Scenario: A hook run that is not a push is skipped
- **WHEN** the hook runs with no pushed ref, as under `make hooks` and in CI, or for a tag
- **THEN** it SHALL exit 0

### Requirement: Claude and Codex are stopped by the same hooks

The agent hooks SHALL be the same files for Claude and Codex and SHALL deny, with the steps to
take, a new branch with no issue number and a push or new pull request with no passing verdict.

#### Scenario: An agent is stopped before a push or a pull request without a review
- **WHEN** an agent pushes a branch or opens a pull request and `HEAD` has no passing verdict
- **THEN** the hook SHALL deny the call and give the steps to review, fix and record
- **AND** it SHALL allow the call once the verdict is recorded, and SHALL ignore a branch
  delete, a tag push, a dry run and text that only mentions the command
- **AND** it SHALL deny a push of several branches at once

#### Scenario: An agent cannot create a branch with no issue number
- **WHEN** an agent creates `feat/retry` with `git switch -c`, `git checkout -b` or `git branch`
- **THEN** the hook SHALL deny the call
- **AND** it SHALL allow a name with an issue number, `release/*`, and a switch, delete, list
  or query

#### Scenario: Codex runs the same pull request hooks as Claude
- **WHEN** the repository is opened in Codex
- **THEN** `.codex/hooks.json` SHALL run `branch-issue-link.sh`, `pr-preflight-gate.sh` and
  `pr-issue-link.sh`, the files `.claude/settings.json` runs

### Requirement: The pull request shows the self-review

The `PR gates` check SHALL require a passing Self-review section in the pull request body, and
the repository SHALL ship the templates for a pull request and a review.

#### Scenario: A pull request without a passing Self-review section fails gate 6
- **WHEN** a pull request body has no `self-review:v1` marker with verdict `pass` or `accepted`
- **THEN** the `PR gates` check SHALL fail and say how to add the section
- **AND** the `skip-self-review` label and bot authors SHALL pass

#### Scenario: The templates for a pull request and a review ship with the repo
- **WHEN** a contributor opens a pull request or writes a review
- **THEN** the pull request template SHALL have "Where to look hardest", "Decisions to discuss"
  and "Self-review" sections
- **AND** `.claude/skills/review-pr/templates/` SHALL hold the review comment format with the
  three severities and a filled self-review example
