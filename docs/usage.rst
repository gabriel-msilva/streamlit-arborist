.. _usage:

=====
Usage
=====

.. currentmodule:: streamlit_arborist

*streamlit-arborist* displays trees with
`react-arborist <https://github.com/brimdata/react-arborist>`_, which only renders the rows in
view, so large trees stay fast.
Not every feature of *react-arborist* is available.

It has three functions:

- :py:func:`tree_view` displays a tree that the user can open and close, but not select from.
- :py:func:`tree_select` lets the user select one or several nodes, e.g. in a file picker.
- :py:func:`tree_checkbox` lets the user check nodes, with checks that cascade from parents to
  children, e.g. to pick categories.

They share the parameters for data, appearance and search.

.. seealso::

    See all parameters in the :ref:`api`.

Data
----

The data is a list of dicts, one per node, with these keys:

* ``id``: a unique string (required).
* ``name``: the text to display (optional, the ID by default).
* ``children``: a list of nested nodes (optional).

The examples on this page use this data:

.. code-block:: python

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

Nodes may have other keys too:

.. code-block:: python

    data = [
        {"id": "1", "name": "Node 1", "description": "This is node 1"},
        {"id": "2", "name": "Node 2", "description": "This is node 2"},
    ]

Use other keys for the IDs and children with ``id_accessor`` and ``children_accessor``:

.. code-block:: python

    from streamlit_arborist import tree_select

    data = [{"key": "A", "contents": [{"key": "A.1"}, {"key": "A.2"}]}]
    tree_select("Select a node", data, id_accessor="key", children_accessor="contents")

Passing different data on a rerun updates the tree.
With a ``key``, nodes keep their open/closed state as long as their ID doesn't change.
Without one, the tree starts over.

Display only (``tree_view``)
----------------------------

:py:func:`tree_view` shows a tree without a label and returns ``None``.
The user can open and close its nodes, but not select them.

.. code-block:: python

    from streamlit_arborist import tree_view

    tree_view(data)

Selection (``tree_select``)
---------------------------

:py:func:`tree_select` lets the user select a leaf node, and returns its ID.

.. code-block:: python

    >>> from streamlit_arborist import tree_select
    >>> tree_select("Select a node", data)
    '1.1'

The user can:

- Click a leaf node to select it.
- Click an internal node, or its chevron, to open or close it.
- Move with the arrow keys, and press :kbd:`Space` to select a leaf node or open and close an
  internal node.

Select a node when the tree first renders by passing its ID as ``default``:

.. code-block:: python

    tree_select("Select a node", data, default="2.1")

``default`` only sets the starting selection.
Changing it on a later rerun doesn't change the selection of a widget with a ``key``.
To change the selection, see :ref:`changing-the-selection`.

Set ``selection_mode="single-node"`` to also select internal nodes.
Then the user can:

- Click the chevron to open or close a node.
- Click the row to select it.
- Double-click the row to select it and open/close it.
- Press :kbd:`Space` to select the focused node.

.. code-block:: python

    >>> tree_select("Select a node", data, selection_mode="single-node")
    '2'

Set ``selection_mode="multi-leaf"`` or ``selection_mode="multi-node"`` to select several nodes,
like in a file explorer:

- Click a node to select only that node.
- :kbd:`Ctrl`-click (:kbd:`Cmd`-click on macOS) a node to add it to or remove it from the selection.
- :kbd:`Shift`-click a node to select the range from the last selected node.
- Press :kbd:`Space` to add the focused node to or remove it from the selection.

It returns the IDs of the selected nodes, in tree order:

.. code-block:: python

    >>> tree_select("Select nodes", data, selection_mode="multi-leaf", default=["1.1", "2.1"])
    ['1.1', '2.1']

Checkboxes (``tree_checkbox``)
------------------------------

:py:func:`tree_checkbox` shows a checkbox on each row, and returns the IDs of the checked nodes,
in tree order.
Checking an internal node checks its children, and a node with only some of its children checked
looks *indeterminate*.

.. code-block:: python

    from streamlit_arborist import tree_checkbox

    tree_checkbox("Check nodes", data)

The user can:

- Click the chevron of an internal node to open or close it, without changing its check.
- Click a row, or its checkbox, to check or uncheck it.
- Double-click an internal row to check or uncheck it and open or close it.
- Press :kbd:`Space` on a focused row to check or uncheck it.

Check nodes when the tree first renders with ``default``.
Checking an internal node also checks its children, so the value can have more IDs than ``default``:

.. code-block:: python

    >>> tree_checkbox("Check nodes", data, default=["1"])
    ['1', '1.1', '1.2']

``default`` only sets the starting checked nodes.
Changing it on a later rerun doesn't change the checked nodes of a widget with a ``key``.

When ``data`` changes, a widget with a ``key`` cascades its value again, keeping the IDs
that are still in ``data``.

- In ``"multi-node"``, the value includes checked parents, so they also check the children
  added to them.
- In ``"multi-leaf"``, new children start unchecked.

Choose which checked nodes it returns with ``selection_mode``, and whether checks cascade
with ``cascade``:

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
        Internal nodes without leaves below them, like empty ones, have no checkbox.
      - Only leaves have checkboxes.
        Clicking an internal row opens or closes it.

.. code-block:: python

    >>> tree_checkbox("Check nodes", data, selection_mode="multi-leaf", default=["2"])
    ['2.1', '2.2']

Labels
------

:py:func:`tree_select` and :py:func:`tree_checkbox` take a label first, shown above the
tree, then the data.
All other arguments are keyword-only.

The label also names the tree for screen readers, so it's required even when it isn't shown.
Hide it with ``label_visibility="hidden"``, which keeps its space so the tree lines up
with other widgets, or ``label_visibility="collapsed"``, which removes the space too:

.. code-block:: python

    tree_select("Files", data, label_visibility="collapsed")

Add a tooltip next to a visible label with ``help``:

.. code-block:: python

    tree_select("Files", data, help="Pick the file to open.")

Keys
----

Without a ``key``, each tree gets a key generated from the arguments that define it, like
``data`` and ``label``.
Changing them starts the tree over, while changing other arguments, like ``search_term``,
keeps its selection and open nodes.
See the arguments of each function in the :ref:`api`.

Two trees with the same values for these arguments need different keys, even if one is
in the sidebar or they're in different forms.
Otherwise, they raise Streamlit's duplicate key error.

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

The tree drops the IDs that aren't in ``data`` or that ``selection_mode`` can't select,
and :py:func:`tree_checkbox` cascades them like ``default``.
Assigning anything but a dict with a list of IDs under ``"selection"`` raises :py:exc:`TypeError`.

Callbacks
---------

:py:func:`tree_select` and :py:func:`tree_checkbox` call ``on_change`` when the user
changes their value.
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

``disabled=True`` keeps the user from changing the value of :py:func:`tree_select` and
:py:func:`tree_checkbox`.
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
unchecking an ancestor leaves them as they are.

Appearance
----------

Set icons for *open* and *closed* internal nodes and for *leaf* nodes with ``icons``:

.. code-block:: python

    tree_select("Select a node", data, icons={"open": "📂", "closed": "📁", "leaf": "📄"})

Material Symbols icons work too:

.. code-block:: python

    tree_select(
        "Select a node",
        data,
        icons={
            "open": ":material/folder_open:",
            "closed": ":material/folder:",
            "leaf": ":material/docs:",
        },
    )

The tree is as tall as its visible rows, up to ten rows, and scrolls past them.
Set ``height="content"`` to show all visible rows, ``height="stretch"`` to fill a container
with a fixed height, or a height in pixels, which includes the label:

.. code-block:: python

    with st.container(height=400):
        tree_select("Select a node", data, height="stretch")

Set ``width="stretch"`` (the width of the parent container) or a width in pixels.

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

Only show the nodes whose displayed name contains ``search_term``, ignoring case, and
their parents:

.. code-block:: python

    tree_checkbox("Check nodes", data, search_term="Child")

Combine it with `st.text_input() <https://docs.streamlit.io/develop/api-reference/widgets/st.text_input>`_
to let the user search:

.. code-block:: python

    import streamlit as st

    search_term = st.text_input("Search")
    tree_checkbox("Check nodes", data, search_term=search_term)
