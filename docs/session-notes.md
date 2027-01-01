# Session notes

Newest entry first. Each entry covers where the session ended, what I struggled with, commands to revisit, and what to try next.

## 2027-01-01 — Session 5 (done)

- **Status:** Session 4 leftovers done on 2026-12-29: package public, `0.1.1` tags verified (same digest for `0.1.1`, `latest` and `sha-612344c`), issues moved to a closed `v0.1.1` milestone, board cleaned. Session 5 done: #60 repository interface (PR #64), #61 Compose with Postgres (PR #65), #62 Postgres repository (PR #66), #63 Postgres in CI (PR #68), and the `v0.2.0` release (PR #67). `0.2.0` and `latest` are on GHCR with the same digest. This completes Session 5 and the numbered plan: Sessions 6–10 are replaced by scenario work, starting with Scenario 1, Campaign launch.
- **Decisions worth remembering for interviews:**
  - `LinkRepository` is a `typing.Protocol`: structural typing checked by mypy wherever an object is used as one. Implementations also subclass it, so mypy checks them where they're defined (that came from my review on #64).
  - Strategy chosen by config: `DATABASE_URL` set → Postgres, unset → SQLite. Only `get_repository` names a backend.
  - In Postgres a failed statement aborts the whole transaction, so each repository method runs in its own. Without it, the retry after a duplicate code failed with `InFailedSqlTransaction`. SQLite doesn't behave this way, which is why the tests go through the interface and run on both backends.
  - Connection pool per process: connecting to Postgres costs a round trip and authentication, too slow per request.
  - `depends_on: condition: service_healthy`: plain `depends_on` only waits for the container to start, not for Postgres to accept connections.
  - CI uses a service container, a fresh Postgres per run. In CI a missing `TEST_DATABASE_URL` fails the Postgres tests instead of skipping them, because a skipped test looks green.
  - Why Postgres at all: SQLite can't be shared by several instances or a worker, and lives inside the container. Stateless app servers and shared state elsewhere is the first step of horizontal scaling.
- **Struggled with:**
  - Reviews: #64 got a real review, with a comment that changed the code. #65, #66 and #68 were merged with no comments, #66 (160 lines, the largest PR so far) 7 minutes after it was opened.
  - Changing the plan mid-session: proposed observability and a load test before Postgres, then went back to the original plan. Fine, but the trade-off (what the metrics would and wouldn't show) took a while to settle.
  - Understanding where a `Protocol` is enforced: at the call site by the parameter type, and at the class only when it subclasses the Protocol.
- **Went well:** the review loop on #64 (comment, fix commit, reply, updated description) was the first complete one on this repo. #68 proved CI catches broken Postgres SQL with a deliberate failing commit in a draft PR, then dropped it with `--force-with-lease`.
- **Commands to revisit:** `docker compose up --build --wait`, `docker compose exec db psql`, `docker compose down -v`, `docker buildx imagetools inspect`, `gh pr create --draft`, `gh pr ready`, `git push --force-with-lease`, `gh run view --log`.
- **Ideas:** observability (`/metrics`, request latency and errors) plus a Locust load test comparing SQLite and Postgres; close the Postgres pool in a FastAPI lifespan; schema migrations (Alembic) once the schema changes, which the campaign scenario will force.
- **Try next:** start Scenario 1 by reading the PM's ticket and asking questions before writing any issue. Leave at least one comment on every PR before merging, even if it's only "checked X, looks right".

## 2026-12-29 — Session 4 (done)

- **Status:** Done: #42 release-please (PR #53) and the `v0.1.0` release (PR #54) on 2026-11-10; #43 Dockerfile (PR #55) and #44 GHCR image (PR #56) today. This completes Session 4. The first image is `ghcr.io/matheusmsil/url-shortener:sha-a858e4a`. Milestone `v0.2.0` moved to 2027-01-30.
- **Still to check:**
  - The GHCR package's visibility: new packages are private, so make it public and `docker pull` it without logging in.
  - The next release PR (`v0.2.0`) should push the image tags `0.2.0` and `latest`.
  - The project board's "In progress" column is full of finished items. Turn on the Workflows "Item closed → Done" and "Pull request merged → Done", and move the old closed items.
- **Decisions worth remembering for interviews:**
  - Layer order for caching: lockfile and `uv sync` before `COPY app/`, so a code change reuses the dependency layer (verified: `CACHED`).
  - Non-root container user; `/app` owned by root, only `/data` writable.
  - Exec-form `CMD` so Uvicorn is PID 1 and gets `SIGTERM`: `Exited (0)`, not `137`.
  - Build once, tag by SHA (immutable, for deploys and rollbacks); version and `latest` only on releases.
  - `GITHUB_TOKEN` with `packages: write` for GHCR. Tag builds depend on release-please's personal token, because events from `GITHUB_TOKEN` don't trigger workflows.
- **Struggled with:**
  - #43 and #44 started with one-line issue bodies and no Done when, and #44's code was written on `main` before the branch existed.
  - PR #55 was merged without a review, a minute after it was opened.
  - PR #56 was merged with the placeholder `<!-- link to the image run -->` still in "How it was tested", so the run link is missing from the commit on `main`.
- **Went well:** "How it was tested" on #55 came from real command output, one line per Done when item. #44 split its checks into what the PR can prove and what can only be verified after merging, so `checklists` didn't block on things it couldn't prove.
- **Commands to revisit:** `docker build`, `docker run --rm -p`, `docker history`, `docker inspect`, `docker exec`, `gh run watch --exit-status`.
- **Try next:** in Session 5, write the Done when before creating the branch, and reread the whole PR description, placeholders included, right before merging.

## 2026-11-06 — Session 3 (done)

- **Status:** Done: #36 create links (PR #39), #37 redirect (PR #40), #38 stats (PR #41), and an extra, #45 Postman collection (PR #46). This completes Session 3. Session 4 issues are ready: #42 release-please, #43 Dockerfile, #44 GHCR image.
- **Decisions worth remembering for interviews:**
  - Code uniqueness is enforced by the primary key, not by checking first, which would race under concurrent requests.
  - Codes come from `secrets` (7 base62 characters). A counter avoids collisions but makes links enumerable.
  - Redirects use 302, not 301, because browsers cache a 301 and the clicks would never be counted.
  - Clicks are incremented in one SQL statement (`clicks = clicks + 1`), so concurrent clicks aren't lost. 3 parallel redirects counted 3.
  - `GET /{code}` matches any single-segment path, so `/health` must be registered before it.
  - Per-link click counts don't belong in Prometheus: one series per link is high cardinality.
- **Struggled with:**
  - The review step was skipped on every PR (#39, #40, #41, #46), although the Session 3 plan asked for a self-review or an AI review before merging.
  - Commit titles: the service commit was first titled `feat: add POST /links endpoint`. Fixed with `git commit --amend -m` before pushing.
  - Issue setup: #38 was created without assignee and milestone, and #45 with an empty body.
  - Staging is a snapshot: a file changed after `git add` showed as `AM` and had to be added again.
  - Tools: `/docs` can't show a redirect, because `fetch` follows it and CORS blocks the target site. DBeaver kept the deleted `links.db` open and failed with `SQLITE_READONLY_DBMOVED` until reconnected.
- **Went well:** the PR descriptions from #39 on explained decisions and trade-offs, not just changes. Every commit passed the checks on its own, and #41 was kept as one commit because its rename crossed all layers.
- **Commands to revisit:** `git commit --amend -m`, `git status --short` (reading `A`, `M` and `AM`), `curl -i`, `sqlite3`.
- **Ideas:** Prometheus and Grafana after Session 5, with a `/metrics` endpoint and no per-link series. Postman tests with `pm.test`.
- **Try next:** in Session 4, review each PR before merging, or remove the review step from the plan on purpose instead of skipping it.

## 2026-11-05 — Session 2 (done)

- **Status:** Done: #21 dependency cache (PR #32) and #22 required checks on `main` (PR #33). This completes Session 2. Both items left open on 2026-11-04 are resolved: squash commits now use the PR title and description, and the title test ran on PR #32.
- **Results worth remembering:**
  - The cache works but didn't make CI faster: restoring it takes ~2 s, about what the install saves, and runs stayed at ~16 s. It should pay off once dependencies grow.
  - `main` now requires `checks`, `pr-title` and `checklists`, and branches must be up to date. PR #33 was blocked by `checklists` until #22's boxes were checked.
- **Struggled with:**
  - PR #32 was merged with its original description, so commit `4422acc` on `main` says the cache makes CI "a few seconds faster" and has no run times, while the box saying it did was checked. Since descriptions now become the commit body, these mistakes are permanent.
  - Running `git revert HEAD` twice reverted the revert. Caught before pushing and fixed with `git reset --hard HEAD~1`.
  - PRs #32 and #33 were merged without the review I had planned.
- **Went well:** PR #33 had the best description so far: the What covered the ruleset change that isn't in the diff, the Why explained the trade-off, and How it was tested linked the failing run.
- **Commands to revisit:** `git reset --hard HEAD~1`, `git revert` (and why running it twice undoes itself), `gh pr edit --title`, `gh run rerun --failed`.
- **Try next:** in Session 3, write each PR description like #33 before asking for a review, and wait for the review before merging.

## 2026-11-04 — Session 2 (in progress)

- **Status:** Done: #19 ruff and mypy (PR #23), #20 CI workflow (PR #24), #25 PR title and checklist checks (PR #26), #27 clearer PR template comments (PR #29). Next: #21 (cache dependencies, baseline is 13–18 s per run without cache) and #22 (require CI on `main`, including `pr-title` and `checklists`).
- **Still open from today:**
  - The squash merge setting is still `COMMIT_OR_PR_TITLE`, so single-commit PRs put the commit title on `main` and skip the title check. Change it to the PR title.
  - The title test from #25 never ran: give a PR an invalid title, watch `pr-title` fail, then fix it.
- **Struggled with:**
  - Merging before the work was finished: #24 without a review and with a non-conventional title (`Add ci workflow` is now on `main`), #26 with two "Done when" boxes checked but not done, #29 with the description copied unchanged from #28.
  - Committing new work on the branch of an already merged PR (#28). Fixed with a new branch from `main` and `git cherry-pick`.
  - Pushing after an amend: the branch diverges, so it needs `git push --force-with-lease`.
- **Commands to revisit:** `git cherry-pick`, `git revert`, `gh run rerun --failed`, `gh pr checks --watch`, `gh pr close --delete-branch`.
- **Ideas:** a third issue form for `chore`/`ci` tasks, since neither existing form fits them.
- **Try next:** before each merge, reread the issue's "Done when" and open each link in "How it was tested". Only check a box after doing the work.

## 2026-11-04 — Session 1 (done)

- **Status:** Done: #4 (PR #16), the project skeleton with uv, FastAPI, `GET /health` and one test. This completes Session 1. Still to confirm: both issue forms appear when opening a new issue, the check left from #2.
- **Struggled with:**
  - PR descriptions still took review rounds: "How it was tested" first listed what was added instead of what was checked, and the Why said the health endpoint was for CI instead of for whatever runs the app.
  - After the last session: committed the notes on `main` before creating the branch, and merged #15 with an empty description, so #14 had to be closed by hand.
  - Telling apart `--amend`, `--fixup` and `reword` for fixing an older commit.
- **Commands to revisit:** `git rebase -i` with `reword`, `git commit --fixup=reword:<hash>`, `git branch -f main origin/main`, `git log origin/main..HEAD`.
- **Ideas:** add uv to `docs/dev-environment.md`. Check whether `httpx2` is the official replacement Starlette's warning suggests.
- **Try next:** in Session 2, write "How it was tested" from the CI results of your own PR, including the one that fails on purpose.

## 2026-11-02 — Session 1 (in progress)

- **Status:** Done: #6 (PR #7), #8 (PR #10), #9 (PR #11), #2 (PR #12) and #3 (PR #13). Also set up the terminal and the git identity on this machine. Next: #4 (project skeleton), the last issue in Session 1. Also confirm both issue forms appear when opening a new issue, the check still open from #2.
- **Struggled with:**
  - PR descriptions: #7, #10, #11 and #12 skipped What, Why or How it was tested. #13 was the first with all three, and it took a review to make them specific.
  - PR #12 was merged without the review I had planned.
  - Commits on #10 and #11 had the wrong author because `user.name` and `user.email` weren't set, which added a `Co-authored-by` line to the squash message.
  - Telling apart `main` and `origin/main`, `fetch` and `pull`, and how rebase rewrites commits.
- **Commands to revisit:** `git pull --ff-only`, `git pull --rebase`, `git commit --amend`, `git commit --fixup`, `git rebase -i --autosquash`, `git push --force-with-lease`.
- **Try next:** run #4 through the full loop in several small commits, then ask for a review before merging.

## 2026-11-01 — Session 1 (in progress)

- **Status:** Done: ruleset, labels, milestone, board, issues #1–#4, and PR #5 (closes #1). Next: #2 (templates), #3 (`CONTRIBUTING.md`), #4 (project skeleton).
- **Struggled with:** finding the labels page and renaming board columns. The ruleset also needed fixing: a coverage rule and last-push approval don't suit a solo repo with no CI yet.
- **Commands to revisit:** `git switch -c`, `git push -u`, `git fetch --prune`, and why `git branch -D` is needed after a squash merge.
- **Try next:** run #2 through the full loop without step-by-step instructions, then ask for a review.
