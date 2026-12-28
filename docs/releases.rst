.. _releases:

=============
Release Notes
=============

.. currentmodule:: streamlit_arborist

Version 1.0.0 (unreleased)
--------------------------

Enhancements
~~~~~~~~~~~~

* Migrated :py:func:`tree_select` and :py:func:`tree_checkbox` to Streamlit's
  `custom components v2 <https://docs.streamlit.io/develop/concepts/custom-components/components-v2>`_.
  The trees render in the app page instead of an iframe and use the app's font.
* Added a new :py:func:`tree_view`, a tree that the user can open and close, but not select from.
* Added the ``"multi-leaf"`` and ``"multi-node"`` selection modes to :py:func:`tree_select`,
  to select several nodes with :kbd:`Ctrl`-click and :kbd:`Shift`-click, like in a file explorer.
* Added ``selection_mode`` and ``cascade`` to :py:func:`tree_checkbox`, to return only
  the checked leaf nodes, or check each node on its own.
* Added ``disabled`` and ``disable_select`` to :py:func:`tree_select` and :py:func:`tree_checkbox`,
  to disable the widget or some of its nodes.
* Added ``args`` and ``kwargs`` to :py:func:`tree_select` and :py:func:`tree_checkbox`,
  to pass arguments to ``on_change``.
* :py:func:`tree_select` and :py:func:`tree_checkbox` show a selection assigned to
  ``st.session_state[key]``, e.g. in a callback.
* Type checkers use the package's type hints, and the return type of :py:func:`tree_select`
  follows ``selection_mode``.

API changes
~~~~~~~~~~~

* Renamed ``tree_view()`` to :py:func:`tree_select`.
* :py:func:`tree_view` is now a different function: a display-only tree, which always
  returns ``None``.
  Most calls written for 0.x raise :py:exc:`TypeError`, but ``value = tree_view(data)``
  silently gets ``None``.
* Replaced ``select_internal_nodes`` with ``selection_mode`` in :py:func:`tree_select`:
  ``"single-leaf"`` (the default) or ``"single-node"`` instead of ``False`` or ``True``.
* Replaced ``selection`` in :py:func:`tree_select` and ``checked`` in :py:func:`tree_checkbox`
  with ``default``, which only sets the starting selection.
  It raises :py:exc:`ValueError` for nodes that aren't in ``data`` or that the widget can't select.
* :py:func:`tree_select` returns the selected node's ID instead of its data, and
  :py:func:`tree_checkbox` returns the checked IDs in tree order instead of alphabetical order.
* With a ``key``, ``st.session_state[key]`` holds a dict with the selected or checked IDs
  under ``"selection"``, instead of the value. (following components v2 change)
* Node IDs must be unique, non-empty strings, or the trees raise an error.
* When ``data`` changes, :py:func:`tree_checkbox` with a ``key`` keeps its checked nodes
  that are still in ``data``, instead of resetting them to ``default``.
* :py:func:`tree_select` has a chevron to open or close internal nodes, like :py:func:`tree_checkbox`.
  With ``selection_mode="single-node"``, it replaces the icon as the control to open or close them.
* ``width`` takes ``"stretch"`` (the new default) or pixels instead of a CSS width, and ``height``
  takes ``"auto"`` (the new default, up to ten rows), ``"content"``, ``"stretch"`` or pixels.

Dependencies
~~~~~~~~~~~~

* Requires Streamlit 1.52.0 or later and Python 3.10 or later.
* Added support for Python 3.14.

Bug fixes
~~~~~~~~~

* Fixed nodes without a ``name`` showing an empty label when ``id_accessor`` isn't ``"id"``.
* Fixed the value of the first run: :py:func:`tree_select` returned ``None`` instead of its
  selection, and :py:func:`tree_checkbox` returned its checked nodes without cascading them.
* Fixed :py:func:`tree_select` and :py:func:`tree_checkbox` rerunning the app once after they load,
  or after the app changes their selection
  (`#13 <https://github.com/gabriel-msilva/streamlit-arborist/issues/13>`_).
* Fixed :py:func:`tree_select` and :py:func:`tree_checkbox` without a ``key`` losing their
  selection when an argument like ``search_term`` or ``icons`` changes.
* Fixed ``search_term`` matching nodes by any value in their data, like their ID, instead
  of only by their displayed name.
* Fixed :kbd:`Space` on internal nodes: :py:func:`tree_checkbox` also opened or closed them,
  and :py:func:`tree_select` didn't select them when internal nodes can be selected.
  After a click on a checkbox, :kbd:`Space` acted on the row clicked before.
* Fixed screen readers reading the icons, "Collapse" or "Expand", and the node IDs of
  :py:func:`tree_checkbox`'s checkboxes in the rows, instead of only their labels.
* Fixed :py:func:`tree_checkbox`'s checkboxes looking different from ``st.checkbox()``,
  and the hover color of its chevrons in dark themes.
* Fixed the rows moving sideways when the icon font loads, like on the first visit to an app.

Version 0.4.1 (2026-10-14)
--------------------------

Bug fixes
~~~~~~~~~

* Fixed :py:func:`tree_checkbox` resetting checked nodes when the component is resized,
  e.g. when toggling the sidebar with ``layout="wide"``
  (`#9 <https://github.com/gabriel-msilva/streamlit-arborist/issues/9>`_).
* Fixed ``tree_view()`` and :py:func:`tree_checkbox` not updating when ``data``
  changes between reruns.
  Nodes keep their open/closed state if their ID is unchanged.

Version 0.4.0 (2026-06-19)
--------------------------

Enhancements
~~~~~~~~~~~~

* Added :py:func:`tree_checkbox` component for checkbox-based multi-select with cascading
  parent/child semantics
  (`#5 <https://github.com/gabriel-msilva/streamlit-arborist/issues/5>`_).

Version 0.3.0 (2026-02-11)
--------------------------

Enhancements
~~~~~~~~~~~~

* Added support to select internal nodes in ``tree_view()``
  (`#3 <https://github.com/gabriel-msilva/streamlit-arborist/issues/3>`_).
  When ``select_internal_nodes=True``, the behavior of internal nodes changes:

  - Click the icon to toggle open/closed
  - Click the label to select
  - Double-click the label to select and toggle

Version 0.2.1 (2025-08-24)
--------------------------

Enhancements
~~~~~~~~~~~~

* Added support to `Material Symbols <https://fonts.google.com/icons?icon.style=Rounded>`_
  (rounded style) icons.
