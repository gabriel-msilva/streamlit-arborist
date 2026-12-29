# Contributing to streamlit-arborist

Thanks for your interest in contributing!
Bug reports and feature ideas are welcome in the
[issue tracker](https://github.com/gabriel-msilva/streamlit-arborist/issues).

This repository is based on the
[streamlit/component-template](https://github.com/streamlit/component-template) template.
See the Streamlit documentation on
[custom components](https://docs.streamlit.io/develop/concepts/custom-components) for background.

The project has two parts:

- A Python package in [streamlit_arborist/](./streamlit_arborist/) that exposes the components.
- A React frontend in [streamlit_arborist/frontend/](./streamlit_arborist/frontend/) that renders
  the trees.

## Setup

Development tools and commands are managed with [mise](https://mise.jdx.dev/installing-mise.html).
After installing it, run from the repository root:

```sh
mise install
mise run setup
```

List all available commands with `mise tasks`.

> [!NOTE]
> `uv` picks the Python version from [.python-version](./.python-version), which is the oldest
> supported version.

## Running the example app

Start the Streamlit backend and the frontend build in watch mode in parallel:

```sh
mise run backend ::: frontend
```

Open the app running at <http://localhost:8501>.
The `frontend` task rebuilds the assets in `streamlit_arborist/frontend/build/` when the frontend
changes, and Streamlit serves the new files.
Reload the page to see the changes.

Streamlit finds the assets through the component manifest in
[streamlit_arborist/pyproject.toml](./streamlit_arborist/pyproject.toml), and only if the build
directory exists when it starts.
`mise run setup` builds the frontend once for that.

## Testing

Unit tests in [tests/unit/](./tests/unit/) cover the Python logic without a browser:

```sh
uv run pytest tests/unit
```

End-to-end tests in [tests/e2e/](./tests/e2e/) use `pytest` and Playwright.
They use the built frontend assets, so keep `mise run frontend` running, and run all tests with:

```sh
mise run tests
```

The tests open a browser window.
Extra arguments are passed to pytest, for example `mise run tests -- -k checkbox`.

To test the built frontend headlessly in Firefox and Chromium, as CI does:

```sh
mise run build
uv run pytest --browser firefox --browser chromium
```

### Writing end-to-end tests

Each test module opens a Streamlit app from [tests/e2e/apps/](./tests/e2e/apps/), named by the
`app` marker.
The `open_app` fixture starts the app's server once per session and opens it in the browser.
Servers use a pinned light theme, so colors don't change with Streamlit's defaults.
Test the dark theme with `pytest.mark.app("tree_select.py", theme="dark")`.

The [tree_view.py](./tests/e2e/apps/tree_view.py),
[tree_select.py](./tests/e2e/apps/tree_select.py) and
[tree_checkbox.py](./tests/e2e/apps/tree_checkbox.py) apps pass the arguments of `open_app()` to
their component and show its value as `Value: ...`, so each test states its inputs:

```python
pytestmark = pytest.mark.app("tree_select.py")


def test_that_returns_selected_id(page: Page, open_app):
    open_app(data=[{"id": "1", "name": "Unread"}])

    row(page, "Unread").click()

    expect_value(page, "1")
```

For scenarios that rerun the app, like changing `data`, add a small app to `tests/e2e/apps/`.
Show its values in captions like `Value: ...`, so tests can find them with `expect_value()`.

The trees look like the widgets of Streamlit 1.52, which newer versions restyle.
Mark tests that compare them with Streamlit's widgets with `native_look` from
[helpers.py](./tests/e2e/helpers.py), so they run only on Streamlit 1.52: locally and in the CI
jobs with the lowest dependencies.

[helpers.py](./tests/e2e/helpers.py) locates rows by label and values by text, never by position.
The [demo app](./demo/streamlit_app.py) only has a smoke test, so changing its layout doesn't break
tests.

### Benchmarking

Staying fast with large trees is what sets streamlit-arborist apart
([#5](https://github.com/gabriel-msilva/streamlit-arborist/issues/5)).
[test_performance.py](./tests/e2e/test_performance.py) checks that a rerun doesn't send an unchanged
tree again: Streamlit sends a cached reference instead of messages of 10 KB or more that didn't
change.

[benchmark_performance.py](./tests/e2e/benchmark_performance.py) times clicks, toggles and reruns of
trees with 1,364 and 11,110 nodes, and measures how much each rerun sends.
It isn't collected with the tests, since timings vary by machine:

```sh
uv run pytest tests/e2e/benchmark_performance.py -s
```

Run it before and after changing what Python sends on each run or the props of react-arborist's
`Tree`, and put both results in the commit message.
react-arborist rebuilds its whole node index when any `Tree` prop changes identity.

Results for 1.0.0 with headless Chromium on an Apple M4 Pro:

| Tree            |  Nodes |  Click | Toggle | `icons` | `disabled` | First load | Per rerun |
| --------------- | -----: | -----: | -----: | ------: | ---------: | ---------: | --------: |
| `tree_view`     |  1,364 |      – | 1.4 ms |  1.4 ms |          – |    68.7 KB |    1.1 KB |
| `tree_select`   |  1,364 | 1.0 ms | 1.6 ms |  1.7 ms |     1.4 ms |    68.8 KB |    1.1 KB |
| `tree_checkbox` |  1,364 | 1.2 ms | 1.3 ms |  1.8 ms |     1.1 ms |    68.9 KB |    1.1 KB |
| `tree_view`     | 11,110 |      – | 2.1 ms |  2.6 ms |          – |   490.1 KB |    1.1 KB |
| `tree_select`   | 11,110 | 0.9 ms | 2.4 ms |  2.5 ms |     2.3 ms |   490.1 KB |    1.1 KB |
| `tree_checkbox` | 11,110 | 1.3 ms | 2.2 ms |  2.5 ms |     2.2 ms |   490.1 KB |    1.1 KB |

Clicks and toggles are the JavaScript time until the next task, before the browser paints.
A rerun takes about 100 ms on localhost, mostly Streamlit's own work, and about 4.5 ms of
JavaScript.
A rerun that changes `icons` or `disabled` also renders the visible rows again: those columns are
the JavaScript time it takes beyond a rerun that changes nothing.

## Linting

`pre-commit` hooks format and lint the code on every commit.
To run them manually on all files:

```sh
mise run lint
```

## Documentation

The documentation in [docs/](./docs/) is written with [Sphinx](https://www.sphinx-doc.org/en/).
Build it at `docs/_build/html/`:

```sh
mise run docs:build
```

Remove the built pages with `mise run docs:clean`.

## Building

Build the frontend at `streamlit_arborist/frontend/build/` and the Python package at `dist/`:

```sh
mise run build
```

The frontend is rebuilt only when its sources change.

## Updating tool versions

Change the versions in [.tool-versions](./.tool-versions) and run `mise install`.
The same file is read by `mise`, the GitHub Actions workflow, and Read the Docs.
`mise` doesn't lock tools declared in `.tool-versions`, so there is no `mise.lock` to update.

## Continuous integration

The [GitHub Actions workflow](./.github/workflows/test-build-release.yaml) runs the `pre-commit`
hooks, the tests, and the documentation build on each pull request and push to `main`.
The tests run on the oldest and newest supported Python versions, each with the lowest versions of
the direct dependencies, locked in `uv.lock`, and with the highest versions.
Pull requests also build the package.

## Commit messages

Start commit messages with a prefix describing the type of change, followed by a short summary in
the imperative mood, for example `FIX: Re-render tree_view when data changes`.

| Prefix     | Use for                                          |
| ---------- | ------------------------------------------------ |
| `FEAT`     | New features                                     |
| `FIX`      | Bug fixes                                        |
| `REFACTOR` | Code changes that don't change behavior          |
| `TST`      | Tests                                            |
| `DOCS`     | Documentation                                    |
| `BLD`      | Build system, dependencies and development tools |
| `CI`       | GitHub Actions workflows                         |
| `AI`       | Instructions and skills for AI coding agents     |

## Releasing

The package version comes from the Git tag.
Pushing a tag makes CI build the package and publish it to PyPI.

1. Add the changes to [docs/releases.rst](./docs/releases.rst) under `Version X.Y.Z (unreleased)`,
   in these sections, in this order, leaving out empty ones:

   | Section      | Changes                                                      |
   | ------------ | ------------------------------------------------------------ |
   | Enhancements | New features and parameters                                  |
   | API changes  | Changes to existing behavior that can break code             |
   | Deprecations | Features that still work but will be removed                 |
   | Dependencies | New required versions of Streamlit or Python, or new support |
   | Bug fixes    | Fixes, starting with "Fixed"                                 |

2. To publish a release candidate, tag the branch's latest commit with `X.Y.ZrcN` and push the tag.
3. When the release is ready, replace `(unreleased)` with the release date, and update the version
   pinned in [demo/requirements.txt](./demo/requirements.txt) for the demo app.
4. After merging to `main`, create a
   [GitHub release](https://github.com/gabriel-msilva/streamlit-arborist/releases/new)
   with a new `X.Y.Z` tag on `main`, using the version as the title.
   Write the notes in Markdown as a **Full Changelog** link comparing with the previous version,
   followed by the version's sections from `docs/releases.rst` as `##` headings.
