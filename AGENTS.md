# AGENTS.md

- [Architecture](#architecture)
- [Vocab](#vocab)
- [Commits](#commits)
- [Pull Requests](#pull-requests)

## Architecture

This is a **Docker-based Django CMS** project. All application code runs inside Docker containers.

- [Services](#services)
- [Make](#make)
- [Setup](#setup)
- [Dependencies](#dependencies)
- [Workflows](#workflows)
- [Gotchas](#gotchas)
- [Lint, Test, Build](#lint-test-build)

### Services

| Service | Container | Port |
| --- | --- | --- |
| Django CMS (app) | `core_cms` | `localhost:8000` |
| PostgreSQL 14.9 | `core_cms_postgres` | `5432` (internal) |
| Elasticsearch 7.17 | `core_cms_elasticsearch` | `localhost:9201` |

### Make

Use the `Makefile` instead of raw `docker compose` commands:

| Command | Purpose |
| --- | --- |
| `make setup` | One-command full setup (see caveat below) |
| `make build` | Build Docker images |
| `make start` | Start containers (`ARGS="--detach"` for background) |
| `make stop` | Stop containers |
| `make clean` | Stop containers, remove volumes and images |

### Setup

```sh
DJANGO_SUPERUSER_PASSWORD=yourpass make setup
```

`make setup` (i.e. `bin/setup-cms.sh`) handles: settings file creation, Docker build, container startup, readiness polling, migrations, superuser creation, CSS build, and `collectstatic`. Non-interactive shells (e.g. agent runs) must set `DJANGO_SUPERUSER_PASSWORD`; a TTY prompts interactively.

_Note: Stale containers errors (e.g. `core_cms_elasticsearch already in use`) come from old Compose state. Ask human whether to remove stale `core_cms*` containers/projects; once resolved, rerun `make setup`._

### Dependencies

- When updating dependencies, use `pnpm` commands (e.g. `uninstall`/`install`); do not hand-edit lockfile entries.
- When installing `@tacc/core-styles`, use a published version from the registry, or a `git+https://github.com/...` spec so install does not require SSH.

### Workflows

- [Docker Compose Overrides](#docker-compose-overrides)
- [Git Worktrees and Docker](#git-worktrees-and-docker)

#### Docker Compose Overrides

If you must edit docker-compose to fix a problem specific to your environment, use [Git Worktrees and Docker](#git-worktrees-and-docker) for a dedicated CMS + Postgres stack per worktree, or [Run Another Project Instance](./docs/run-another-project-instance.md) for a second server on the **same** DB/ES as `make start` (`docker-compose.local-*.yml`).

#### Git Worktrees and Docker

A container runs whichever checkout its Compose file points at, not the worktree you are editing. Keep all edits in the **active workspace** only—do **not** copy them into another checkout.

Per-instance files `docker-compose.agent-<port>.yml` (gitignored) live in the **main checkout**, so you can see which worktree each instance uses and delete worktrees without losing them. Copy [`docker-compose.agent.example.yml`](./docker-compose.agent.example.yml) to start one.

For stand-up, repoint, and verify steps, see [`.agents/skills/core-cms-agent-instance/SKILL.md`](.agents/skills/core-cms-agent-instance/SKILL.md) (`core-cms-agent-instance`).

- For a dedicated agent stack, name the worktree directory after the instance **port** (basename `8002` ↔ `docker-compose.agent-8002.yml` and `-p cms8002`) so checkout, compose file, and Compose project stay aligned across repos, IDEs, and agents.
- Set `build.context` **and** the CMS bind mount to the active worktree, as **absolute paths**. If a gitignored compose file still points at another checkout (including a removed worktree), repoint those paths and recreate the container—do not ask the user unless blocked. (`build: .` builds from the main checkout.)
- Use only that worktree bind mount for `/code`. Do **not** add anonymous volumes on `/code/static` or `/code/taccsite_cms/static` (they hide built CSS from the worktree).
- Recreate the container after editing: `docker compose -f docker-compose.agent-<port>.yml -p cms<port> up -d --build`.
- Keep the same file name and `-p cms<port>` when repointing paths, so the named volumes stay attached.
- In that worktree, create `taccsite_cms/settings/settings_custom.py` from `settings_custom.example.py` and set `PORTAL_SEARCH_INDEX_IS_AUTOMATIC = False` so saving a page does not trigger indexing. When the whole worktree is mounted at `/code`, no separate bind mount is needed for that file.
- Also create `taccsite_cms/settings/settings_local.py` (from `settings_local.example.py`) in that worktree. Core-CMS clients (Core-CMS-Port, Texascale-CMS, APCD-CMS, etc.), which bind-mount individual settings files instead of the whole worktree, need those files present on the host at those paths, or edits land only in the `core_cms_*_settings_data` volume and are lost on restart.
- Omit the `elasticsearch` service. Postgres hostname in `secrets.py` can stay `core_cms_postgres` when the compose file adds that **network alias** on the agent Postgres service.
- Before deleting a worktree, repoint that instance’s paths to another checkout (or `docker compose … down` if retiring the instance).

### Gotchas

- [Settings & Secrets](#settings--secrets)
- [Elasticsearch](#elasticsearch)

#### Settings & Secrets

- **Settings files** are gitignored. Created from `*.example.py` by `bin/setup-cms.sh` or manually.
- **Postgres secret files:** `docker-compose.dev.yml` mounts `./conf/postgres/*.secret` files. These are not required for development and can be ignored.

#### Elasticsearch

- **`secrets.py` Elasticsearch host:** Should be `core_cms_elasticsearch` (the Docker hostname), not `elasticsearch`.
- Docker commands may need `sudo` depending on the environment.

### Lint, Test, Build

As necessary for given task:

- **Lint:** `docker exec core_cms flake8 taccsite_cms/ --max-line-length=120` (pre-existing warnings expected)
- **Tests:** `docker exec core_cms python manage.py test __ANYTHING_YOU_CHANGE_THAT_HAS_TESTS__ --no-input`
- **CSS build:** `docker run --rm -v "$(pwd):/code" -w /code ghcr.io/pnpm/pnpm:12 sh -c "pnpm ci && pnpm run build"`
- **Collect static:** `docker exec core_cms python manage.py collectstatic --no-input`

See `README.md` for full setup instructions.

## Vocab

- Use the word "deleted", not "removed".

## Commits

- **Format:** `.gitmessage` (fallback: `~/.gitmessage`)

## Pull Requests

- **Title:** `.gitmessage` (fallback: `~/.gitmessage`)
- **Description:** `.github/PULL_REQUEST_TEMPLATE.md` (fallback: `~/.github/PULL_REQUEST_TEMPLATE.md`)
  - In general:
    - Create PR as Draft unless otherwise requested.
    - When updating, first re-read the current description, because it may have been edited.
    - Be concise: plain language, simple sentences, present lists as bullets not prose.
    - Explanatory rationale specific to this PR's decisions belong in [review comments](#review-comments), not description.
    - Code comments are only for durable, non-obvious facts for future readers regardless of PR history.
    - Say each fact once (e.g. a dependency named in "Related" should not be repeated in "Notes").
    - Always include a "Notes" section last (uncomment it, even if empty), so any trailing attribution or signature is separate from "UI" content.
  - In "Overview" section, match the template's example length (1 sentence) and density — not just its stated max (1–3), and not a single sentence stitched together from several clauses.
    - Say what changed and (only if omitting it would leave a reviewer confused or suspicious) why, never how.
  - In "Related" section, links to PRs should instead just be raw URLs (because GitHub will auto-create rich links).
  - In "Changes" section:
    - Group changes into one bullet per file.
    - Prefix each bullet with a bold verb as shown in the template.
    - Default to zero explanation per bullet (e.g. `**added** logos`). Leave the detail for the code diff itself — a bullet is not the place to restate what the diff already shows.
    - Name files/identifiers by their bare name (`x-button.css`), not full path, unless the bare name is ambiguous.
    - Describe even the "what" at the highest level that's still meaningful — prefer a general noun ("shared rules") to an enumeration of the specifics behind it ("the such-and-such code block").
    - When several similarly-patterned names are affected the same way (e.g. a rename applied to 3 things), give one example plus `…` instead of listing all of them.
  - In "Testing" section:
    - One action per numbered step.
    - Prefer a step that compares directly against a running reference (e.g. production).
  - In "Notes" section, add tool attribution only once. If the PR description already includes attribution from the authoring environment (e.g. `Made with [Grok Build](https://cursor.com)` appended by Cursor), do **not** add a second line. Otherwise append `Co-authored-by [App](https://your.website)` (e.g. `… [Codex](https://openai.com/codex)`, `… [Claude Code](https://claude.com/claude-code)`).

### Review Comments

- Group it into one self-review with inline comments.
- Prefix each such comment with:
    - either **Explanation:**, **Question:**, **Suggestion:**
    - or appropriate callout syntax (e.g. [GitHub Alerts](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#alerts))
- If commenting on a PR as the user instead of a distinct bot identity, then quote and sign your entire message.
