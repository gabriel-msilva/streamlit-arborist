.. _usage:

=====
Usage
=====

.. currentmodule:: streamlit_arborist

*streamlit-arborist* is mostly a wrapper around `react-arborist <https://github.com/brimdata/react-arborist>`_.
Note that not every feature from *react-arborist* is available in *streamlit-arborist*.

It exposes three custom components:

- :py:func:`tree_view`: display a tree that the user can open and close, but not select from.
- :py:func:`tree_select`: display a tree and let the user pick **one** node.
  Use when the user picks a single node, e.g. file pickers or navigation
- :py:func:`tree_checkbox`: display a tree with a checkbox per row for **multi-selection with cascading**.
  Use when the user picks a *set* of nodes, e.g. picking categories or selecting items for a downstream operation.

Both components share almost all parameters, including appearance and search options.

.. seealso::

    See all available parameters in the :ref:`api`.

Data
----

Like other Streamlit widgets, :py:func:`tree_select` and :py:func:`tree_checkbox` take a label
first, shown above the tree, then the data.
All other arguments are keyword-only.

The label also names the tree for screen readers, so it's required even when it isn't shown.
Hide it with ``label_visibility="hidden"``, which keeps its space so the tree lines up with other
widgets, or ``label_visibility="collapsed"``, which removes the space too:

.. code-block:: python

    tree_select("Files", data, label_visibility="collapsed")

Add a tooltip next to a visible label with ``help``:

.. code-block:: python

    tree_select("Files", data, help="Pick the file to open.")

The data should be a list of dictionaries, where each dictionary represents a node in the tree.
Each node should have the following keys:

* ``id``: unique string (required)
* ``name``: string to display (optional), and
* ``children``: list of nested nodes (optional)

.. code-block:: python

    from streamlit_arborist import tree_select

    data = [
        {
            "id": "1",
            "name": "Child 1",
        },
        {
            "id": "2",
            "name": "Parent 2",
            "children": [
                {"id": "2.1", "name": "Child 2.1"},
                {"id": "2.2", "name": "Child 2.2"}
            ]
        }
    ]

    tree_select("Select a node", data)

You may include additional keys in the node's data:

.. code-block:: python

    data2 = [
        {"id": "1", "name": "Node 1", "description": "This is node 1"},
        {"id": "2", "name": "Node 2", "description": "This is node 2"}
    ]

    tree_select("Select a node", data2)

Change the default key names using ``children_accessor`` and ``id_accessor``.

.. code-block:: python

    data3 = [{"key": "A", "contents": [{"key": "A.1"}, {"key": "A.2"}]}]
    tree_select("Select a node", data3, children_accessor="contents", id_accessor="key")

Passing different data on a rerun updates the tree.
With a ``key``, nodes keep their open/closed state as long as their ID does not change.
Without one, the tree starts over.

Display only (``tree_view``)
----------------------------

:py:func:`tree_view` shows a tree without a label and returns ``None``.
The user can open and close its nodes, but not select them.
It takes the same data and appearance options as the widgets.

.. code-block:: python

    from streamlit_arborist import tree_view

    tree_view(data)

Without a ``key``, two trees with the same data raise Streamlit's duplicate key error, even if one
is in the sidebar or they're in different forms, so give each a different ``key``.

Single selection (``tree_select``)
----------------------------------

:py:func:`tree_select` allows selecting leaf nodes by clicking on them.
The component returns the selected node's ID.

.. code-block:: python

    >>> selected = tree_select("Select a node", data)
    >>> selected
    '1.1'

Row interaction:

- Click a leaf node to select it.
- Click an internal node, or its chevron, to open or close it.
- Use arrow keys and space to interact via the keyboard.

Select a node when the tree first renders by passing its ID as ``default``:

.. code-block:: python

    tree_select("Select a node", data, default="2.1")

Like other Streamlit widgets, ``default`` only sets the starting selection.
Changing it on a later rerun doesn't change the selection of a widget with a ``key``.
To change the selection, see :ref:`changing-the-selection`.

Set ``selection_mode="single-node"`` to allow the selection of internal nodes.
The behavior of internal nodes changes:

- Click the chevron to open or close it
- Click the row to select it
- Double-click the row to select it and open or close it

Selecting an internal node returns its ID too.

.. code-block:: python

    >>> selected = tree_select("Select a node", data, selection_mode="single-node")
    >>> selected
    '2'

Set ``selection_mode`` to ``"multi-leaf"`` or ``"multi-node"`` to select several nodes, like in a
file explorer:

- Click a node to select only that node.
- Ctrl-click (Cmd-click on macOS) a node to add it to or remove it from the selection.
- Shift-click a node to select the range from the last selected node.

The component returns the IDs of the selected nodes, in tree order.

.. code-block:: python

    >>> selected = tree_select("Select a node", data, selection_mode="multi-leaf", default=["1", "2.1"])
    >>> selected
    ['1', '2.1']

Checkbox multi-selection (``tree_checkbox``)
--------------------------------------------

Use :py:func:`tree_checkbox` to let users select multiple nodes with checkboxes.
The component returns a list of checked node IDs, in tree order.

Checking an internal node cascades down to its children, and a node whose children are only
partially checked renders as *indeterminate*.

.. code-block:: python

    from streamlit_arborist import tree_checkbox

    tree_checkbox("Check nodes", data)

Row interaction:

- Click the chevron at the start of an internal row to open/close
  (does not change the check state).
- Click anywhere on a row (or its checkbox) to toggle the check.
  Internal nodes cascade to all children.
- Double-click an internal row to toggle the check *and* open/close in one gesture.
- Press space on a focused row to toggle the check via the keyboard.

Choose which checked nodes the component returns with ``selection_mode``, and whether checks
cascade with ``cascade``:

.. list-table::
    :header-rows: 1
    :stub-columns: 1

    * -
      - ``cascade=True`` (default)
      - ``cascade=False``
    * - ``"multi-node"`` (default)
      - Checking a parent checks its children.
        Returns every checked node.
      - Each node is checked on its own.
    * - ``"multi-leaf"``
      - Checking a parent checks its children.
        Returns only checked leaves.
      - Only leaves have checkboxes.
        Clicking an internal row opens or closes it.

.. code-block:: python

    >>> tree_checkbox("Check nodes", data, selection_mode="multi-leaf", default=["2"])
    ['2.1', '2.2']

Set the nodes checked when the tree first renders with ``default``:

.. code-block:: python

    >>> checked = tree_checkbox("Check nodes", data, default=["1.1"])
    >>> checked
    ['1.1']

Including an internal node auto-checks its children, so the returned list may be a
superset of what you passed in:

.. code-block:: python

    >>> checked = tree_checkbox("Check nodes", data, default=["1"])
    >>> checked
    ['1', '1.1', '1.2']

.. note::

    Like other Streamlit widgets, ``default`` only sets the starting checked nodes.
    Passing a different list on a later rerun doesn't change the checked nodes of a
    widget with a ``key``.

    When ``data`` changes, a widget with a ``key`` cascades its value again, keeping the IDs
    that are still in ``data``.
    In ``"multi-node"``, the value includes checked parents, so they also check the children
    added to them.
    In ``"multi-leaf"``, new children start unchecked.

.. _changing-the-selection:

Changing the selection
----------------------

With a ``key``, ``st.session_state[key]`` holds the selected or checked IDs under
``"selection"``, in every ``selection_mode``.
To change the selection, assign it before the widget renders, e.g. in a callback:

.. code-block:: python

    def clear():
        st.session_state.files["selection"] = []


    st.button("Clear", on_click=clear)
    tree_select("Files", data, key="files", selection_mode="multi-leaf")

The tree drops the IDs that aren't in ``data`` or that ``selection_mode`` can't select, and
:py:func:`tree_checkbox` cascades them like ``default``.
Assigning anything but a dict with a list of IDs under ``"selection"`` raises
:py:exc:`TypeError`.

Callbacks
---------

Like other Streamlit widgets, :py:func:`tree_select` and :py:func:`tree_checkbox` call
``on_change`` when the user changes their value.
Pass arguments to it with ``args`` and ``kwargs``:

.. code-block:: python

    def notify(message, icon):
        st.toast(message, icon=icon)


    tree_select(
        "Select a node",
        data,
        on_change=notify,
        args=("Selection changed",),
        kwargs={"icon": "🌳"},
    )

Disabled trees
--------------

Like other Streamlit widgets, ``disabled=True`` keeps the user from changing the value of
:py:func:`tree_select` and :py:func:`tree_checkbox`.
The user can still open and close nodes and see the help tooltip:

.. code-block:: python

    tree_select("Select a node", data, disabled=True)

Disable selecting some nodes with ``disable_select``, like react-arborist's ``disableSelect``:
``True`` for all nodes, a key in the node data, or a function of the node.
Unlike ``disabled=True``, the widget itself stays enabled:

.. code-block:: python

    data = [
        {"id": "1", "name": "Draft"},
        {"id": "2", "name": "Published", "locked": True},
    ]

    tree_select("Select a node", data, disable_select="locked")
    tree_select("Select a node", data, disable_select=lambda node: node["name"] == "Published")

The user can't select a disabled node, so :py:func:`tree_select` raises :py:exc:`ValueError` if
``default`` includes one.
In :py:func:`tree_checkbox`, ``default`` can check a disabled node, which the user then can't
uncheck.
With ``cascade=True``, the descendants of a disabled node are disabled too, and checking or
unchecking an ancestor leaves them as they are, like in react-checkbox-tree.

Appearance
----------

Set icons for *open*/*closed* internal nodes and *leaf* nodes using the ``icons``
parameter.

.. code-block:: python

    tree_select("Select a node", data, icons={"open": "📂", "closed": "📁", "leaf": "📄"})

Material Symbols icons are also supported.

.. code-block:: python

    tree_select(
        "Select a node",
        data,
        icons={
            "open": ":material/folder_open:",
            "closed": ":material/folder:",
            "leaf": ":material/docs:"
        }
    )

Like ``st.dataframe``, the tree is as tall as its visible rows, up to ten rows, and scrolls past
them.
Set ``height="content"`` to show all visible rows, ``height="stretch"`` to fill a container with
a fixed height, or a height in pixels, which includes the label, like ``st.text_area``:

.. code-block:: python

    with st.container(height=400):
        tree_select("Select a node", data, height="stretch")

Like other Streamlit elements, ``width`` is ``"stretch"``, the width of the parent container, or a
width in pixels.

Customize sizes and padding:

.. code-block:: python

    tree_select(
        "Select a node",
        data,
        row_height=30,
        indent=16,
        padding_top=10,
    )

Search
------

Add a search term to only show nodes whose displayed name contains it, ignoring case:

.. code-block:: python

    tree_checkbox("Check nodes", data, search_term="Child")


Combine it with `st.text_input() <https://docs.streamlit.io/develop/api-reference/widgets/st.text_input>`_
to allow users to search interactively:

.. code-block:: python

    import streamlit as st

    search_term = st.text_input("Search term")
    tree_checkbox("Check nodes", data, search_term=search_term)
