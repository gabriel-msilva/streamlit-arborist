# streamlit-arborist

[![CI - Test, Build and Release](https://github.com/gabriel-msilva/streamlit-arborist/actions/workflows/test-build-release.yaml/badge.svg)](https://github.com/gabriel-msilva/streamlit-arborist/actions/workflows/test-build-release.yaml)
![PyPI - Version](https://img.shields.io/pypi/v/streamlit-arborist)
![PyPI - License](https://img.shields.io/pypi/l/streamlit-arborist)

_streamlit-arborist_ is a [Streamlit](https://streamlit.io) component based on
[react-arborist](https://github.com/brimdata/react-arborist) for visualizing
hierarchical data structures as interactive tree views.

- **Demo application**: [st-arborist-example.streamlit.app](https://st-arborist-example.streamlit.app/)
- **Documentation**: [streamlit-arborist.readthedocs.io](https://streamlit-arborist.readthedocs.io/)

![streamlit-arborist preview](./docs/_static/preview.png)

## Installation

```sh
pip install streamlit-arborist
```

## Basic usage

A minimal `app.py` file with sample data:

- `tree_view()` displays a tree that the user can open and close.
- `tree_select()` lets the user select one or several nodes.
- `tree_checkbox()` lets the user check nodes, with checks that cascade from parents to children.

```python
import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select, tree_view

data = [
    {
        "id": "1",
        "name": "Parent 1",
        "children": [
            {"id": "1.1", "name": "Child 1.1"},
            {"id": "1.2", "name": "Child 1.2"},
        ],
    },
    {
        "id": "2",
        "name": "Parent 2",
        "children": [
            {"id": "2.1", "name": "Child 2.1"},
            {"id": "2.2", "name": "Child 2.2"},
        ],
    },
]

tree_view(data)

selected = tree_select("Select a node", data)
st.write("Selected:", selected)

checked = tree_checkbox("Check nodes", data)
st.write("Checked:", checked)
```

Run Streamlit:

```sh
streamlit run app.py
```

See the [Reference API](https://streamlit-arborist.readthedocs.io/stable/api.html)
for all available parameters.

## Contributing

Contributions are welcome!
See the [contributing guide](https://github.com/gabriel-msilva/streamlit-arborist/blob/main/CONTRIBUTING.md)
to set up a development environment, run the example app and tests, and build the package.
