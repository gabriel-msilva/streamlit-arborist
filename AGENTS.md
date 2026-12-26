# Agent instructions

Read [CONTRIBUTING.md](./CONTRIBUTING.md) first.

## Project layout

```text
.
├── streamlit_arborist/
│   ├── __init__.py      # Python API
│   └── frontend/src/    # React components
├── demo/                # Demo app
├── tests/
│   ├── unit/            # Unit tests
│   └── e2e/             # End-to-end tests
│       └── apps/        # Streamlit apps the end-to-end tests open
└── docs/                # Sphinx documentation and release notes
```

## Changing a component parameter

- Update the signature and docstring in [`__init__.py`](./streamlit_arborist/__init__.py),
  the `data` passed to the component,
  and `args["snake_case_name"]` in `TreeSelect.tsx` or `TreeCheckbox.tsx`.
- Keep parameters shared by both components in sync,
  and pass shared react-arborist props in `useSharedTreeProps()` in `shared.tsx`.
- Add an end-to-end test, and an example to [usage.rst](./docs/usage.rst) if useful.
- Add every user-facing change, including fixes, to [releases.rst](./docs/releases.rst),
  in the section for its kind, listed in [Releasing](./CONTRIBUTING.md#releasing):
  `FEAT` goes in Enhancements, or API changes if it can break code, and `FIX` in Bug fixes.

## Code

- Use blank lines to separate logical blocks of code.
- The docs build uses `--nitpicky`, so broken references in docstrings fail it.

## Testing

- Prefer the [headless test run](./CONTRIBUTING.md#testing) to `mise run tests`.
- Run `mise run frontend:build` after frontend changes, or the tests use stale assets.
- Test Python logic, like validation and cascading, with unit tests in [tests/unit/](./tests/unit/).
- In end-to-end tests, pass the component's arguments to `open_app()`,
  like [test_tree_select.py](./tests/e2e/test_tree_select.py).
  Add a small app to `tests/e2e/apps/` only for scenarios that rerun the app,
  like [test_tree_select_data.py](./tests/e2e/test_tree_select_data.py).
  See [Writing end-to-end tests](./CONTRIBUTING.md#writing-end-to-end-tests).
- Locate elements with [helpers.py](./tests/e2e/helpers.py), by label or text, never by position.
- Wait with `expect()`, never with `wait_for_timeout()` or `time.sleep()`.
- Large trees must stay fast: run the [benchmark](./CONTRIBUTING.md#benchmarking) before and after
  changing what Python sends on each run or the props of react-arborist's `Tree`.

## Writing documentation

In Markdown and reStructuredText, put each sentence on its own line and wrap at 100 characters:

```md
<!-- wrong -->

First sentence. Second sentence.

<!-- right -->

First sentence.
Second sentence.
```

## Commits

Split unrelated changes into separate commits, each with a single prefix.
