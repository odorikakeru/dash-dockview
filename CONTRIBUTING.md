# Contributing to dash-dockview

Bug reports, documentation improvements, tests, and focused feature proposals
are welcome. Keep changes small and compatible with the project's experimental
Dash/React support policy in `README.md`.

## Before starting

- Search existing issues and pull requests before opening a duplicate.
- Discuss significant API or dependency changes in an issue first.
- Use the current `dev` branch and open pull requests against `dev`.
- Do not commit secrets, generated credentials, private packages, or unrelated
  local files.

## Development

Python 3.12+, Node.js, and npm are required. The supported example/test runtime
sets `REACT_VERSION=19.2.4` before importing Dash. Activate the virtual
environment with `source .venv/bin/activate` on POSIX or
`.\.venv\Scripts\Activate.ps1` in Windows PowerShell.

```bash
python -m venv .venv
python -m pip install -e '.[dev]'
npm ci
npm run typecheck
npm run generate
npm run build
npm run format:check
python -m playwright install chromium
python -m pytest
python -m build
```

Edit TypeScript sources in `src/`, not generated Python, metadata, PropTypes,
or bundled JavaScript directly. Run the generator and build, and commit their
outputs when public props or browser code change.

## Dockview Enterprise and licensing compliance

Human contributors and AI coding agents must not copy, recreate, approximate,
reverse-engineer, or bypass Enterprise-only Dockview functionality in the free
implementation. This includes work presented as a workaround, compatibility
layer, independent reimplementation, or unrelated feature.

Before implementing or approving a change, contributors and agents are
responsible for checking Dockview's installed modules, public documentation,
and applicable licenses. Similar-looking behavior is not automatically
compliant. Do not inspect private or unlicensed Enterprise code for guidance.
If feature status or licensing is unclear, stop and open an issue before
coding.

Any future Enterprise integration must use the official package through an
approved, licensed, optional path and must not affect free-tier users.

## Pull request expectations

Pull requests must be submitted for review by a human. AI agents may prepare,
push, and open draft pull requests, but must not mark them ready for review or
submit the final pull request. Before doing so, the human submitter must read
and understand the changes and accept responsibility for the submission; the
use of an agent does not transfer that responsibility.

- Keep each pull request focused and explain the user-visible reason for the
  change.
- Add or update tests for new behavior and regressions.
- Preserve existing callback, persistence, DOM identity, accessibility, and
  React lifecycle behavior unless the change intentionally updates them.
- Update `README.md` and relevant manual tests for public API changes.
- Run the applicable checks above; report any unrelated pre-existing failures.
- Keep generated artifacts, source, tests, and documentation in the same pull
  request.
- Use clear commit messages. Agent-generated commits should include the
  `Co-authored-by` trailer.

By submitting a contribution, you represent that you have the right to provide
it and that it complies with the licenses and commercial boundaries of its
dependencies.
