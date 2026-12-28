# AGENTS.md

Guidance for agents working in this repository.

## Engineering principles

Read `PRINCIPLES.md` for the single-responsibility and function-design rules this project follows.

## Shared conventions

The boundary rules, data-handling guardrails, runtime type-checking notes, naming and
file-naming conventions, tooling summary and the project-memory rule are shared by every
BlueprintX skeleton and live in `.claude/CLAUDE.md` (single source:
`templates/common/CLAUDE.md`). Read that file before editing code: only Claude Code
loads it on its own, other agents must be told to. This file keeps only what is
specific to this skeleton.

⚠️ The shared boundary rule 1 (the seam knows the vendor) has one tier-specific twist here:
a caller imports the seam **package-qualified** —
`from integrations_b3._internal.utils.http_client import request_json` — never a bare
`from utils…`, which resolves only by accident of `sys.path` and breaks once the wheel is
installed.

## What this package is

Clients for the B3 systems a participant uses, plus the public margin simulator. Files B3
publishes for everyone belong to `opendata-b3`. The design is
`.specs/integrations-b3/design.md` in `guilhermegor/greenfield`.

- **Functions, not classes.** A class is only data (a frozen dataclass) or a session's state.
- **One entry point per system with a login:** a context manager that always logs out.
- **Credentials, participant and category codes are arguments.** Never a default, never read from
  a file, never a real value in a test, a page or a fixture.
- **A refused or changed answer raises.** Never return an empty or partial result.
- **A write is never retried by itself:** a timeout does not say whether it was applied.
- **Follow B3's documents** before the old `stpstone` code, and cite them in `References`.
- **Public names have no type prefix** (`symbol`, `timeout`); private names keep it.

## Layout

```
src/integrations_b3/
    margin_simulator/      # the public CORE simulator
    rcf_simulator/         # the RCF simulator API: mutual TLS, OAuth, charged per simulation
    imercado/              # readers of files on disk (imbarq014, rcf) and portal, the RCF download
    line_b3/               # LINE 5.0: session, _transport, _bodies and one subpackage per
                           # subject (account, document, ...), one file per theme
    errors.py              # every error the package raises
    _internal/utils/       # PRIVATE: http_client (requests), browser (playwright), fields, typing/
tests/
    unit/  integration/
```

**Public vs private.** Consumers import `integrations_b3` (your core). Everything under
`integrations_b3._internal` is vendored support code: it ships inside the wheel (so imports
resolve after `pip install`), but the leading underscore marks it off-limits — keep it out
of your public `__all__`. The internal imports are package-qualified
(`from integrations_b3._internal.utils.typing import …`).

## Architecture

- **Data classes live with the functions that take or return them**, in the module of their
  system. Errors live in `errors.py`.
- **Separate I/O from logic**: pure functions in the core, side effects at the edges.
- Reach for a class only when there is **state + lifecycle**, **interface conformance**, or
  **dependency injection** — otherwise a module of functions is the right shape.
- **No redundant package-name subfolder.** When the package's whole purpose is one domain
  (e.g. `calendars`), do **not** nest a subfolder that repeats the package name
  (`src/integrations_b3/integrations_b3-ish/`) — the package name already conveys the scope. Keep
  public modules **flat** at `src/integrations_b3/` (`src/integrations_b3/calendar_br.py`), and put
  non-exported abstract bases / internals under `_internal/`.
- **On migration, reuse the target's own implementation.** When lifting code in from another
  repo, if this project already has an equivalent module (its own `_internal` typing engine, a
  helper), rewrite the imports to **this** project's version and discard the source's duplicate —
  never vendor a second copy (DRY). The scaffold's own `rewrite_internal_imports` embodies this.

## Conventions (inherited from `templates/python-common/`)

- **Ruff**: linter + formatter. Line-length 99, 4-space indent, double quotes, NumPy docstrings.
- **Pre-commit**: ruff, pydocstyle, codespell, commitizen, gitlint, unit + integration
  tests, coverage badge.
- **Tests**: `pytest` — `poe unit_tests`. Write
  pytest-style functions with fixtures, not `unittest.TestCase`.
- **No `.env`** — a distributable library has no runtime env to seed (unlike the service
  tiers), so none is shipped.
- **No logging.** A function returns or raises, and the caller logs. Credentials and tokens never
  appear in an error message.
- **Every imported package is a direct dependency.** If a module `import`s a package, declare
  it in `pyproject.toml` — even when it is already installed transitively via another dep. A
  transitive presence is an accident of another package's tree and breaks silently the day that
  package drops or version-caps it. Run `poetry add <pkg>` for anything you import.

  **This is now enforced, not advised**: `bin/lint_deps.sh` runs `deptry` over `src/` in
  `poe lint`, the `lint-deps` pre-commit hook and CI. Its first run found the rule already
  broken in the tiers that ship it, which is the argument for the gate — the DDD tiers imported
  pandas in five `utils/` modules while declaring it nowhere, reaching them only through a
  business-day calendar that happens to depend on it. Two things worth knowing before working
  around it:

  - **A guarded import is still an import.** `try: import numpy / except ModuleNotFoundError:`
    degrades gracefully at runtime and changes nothing about the declaration — that pattern is
    why `numpy` went undeclared for as long as it did.
  - **Configuration lives in `pyproject.toml`'s `[tool.deptry]` block, never in a shared
    `deptry.toml`.** deptry takes its dependency list from the same file it takes its settings
    from, so `--config <other>` silently re-points it at a manifest that declares nothing.

## Releasing to PyPI

Two workflows ship under `.github/workflows/` (present only when a GitHub remote is set up):

- `release-test-pypi.yaml` — publish to **Test PyPI** first (`workflow_dispatch`).
- `release-pypi.yaml` — publish to **PyPI**, cut a GitHub release, then deploy the **versioned
  docs** with `mike deploy --update-aliases <X.Y> latest` (skipped for prereleases, so a suffixed
  version never moves `latest`).

Both validate the `version` input before anything else runs: `X.Y.Z`, optionally followed by a
PEP 440 pre/post/dev suffix (`1.2.3`, `1.2.3rc1`, `1.2.3-rc.1`, `1.2.3.post1`). A rejected value
means retyping it, not deleting a pushed tag.

**Docs are versioned via [mike](https://github.com/jimporter/mike)** and served from the
`gh-pages` branch — `docs.yml` is a strict *build check only* and never deploys. Pages must be
set to "Deploy from a branch → gh-pages" via `poe enable_pages`, which waits until the first
release creates that branch. See `docs/contributing.md`.

Both gate on the version being greater than what is already published, build with Poetry,
and publish through **OIDC trusted publishing** (`pypa/gh-action-pypi-publish`) — no token
secrets are needed. Register a **pending publisher** once per index (pypi.org and test.pypi.org):

- PyPI: workflow `release-pypi.yaml`, environment `release-pypi`.
- Test PyPI: workflow `release-test-pypi.yaml`, environment `release-test-pypi`.

The first `release-pypi.yaml` run creates the `gh-pages` branch, but `GITHUB_TOKEN` cannot set
the Pages source (it needs admin rights). The `deploy_docs` job prints the remedy in its job
summary: run `poe enable_pages` once afterwards.

## Extending this package

- One module or folder per B3 system, named after the system.
- Each public module has its page in `docs/api/`, registered in `mkdocs.yml`.
