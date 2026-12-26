.. _releases:

=============
Release Notes
=============

.. currentmodule:: streamlit_arborist

Version 1.0.0 (unreleased)
--------------------------

Enhancements
~~~~~~~~~~~~

* Migrated :py:func:`tree_select` and :py:func:`tree_checkbox` to Streamlit's `custom components v2
  <https://docs.streamlit.io/develop/concepts/custom-components/components-v2>`_.
  The trees render in the app page instead of an iframe and use the app's font.
* Added :py:func:`tree_view`, to display a tree that the user can open and close, but not select
  from.
* Added the ``"multi-leaf"`` and ``"multi-node"`` selection modes to :py:func:`tree_select`, to
  select several nodes like in a file explorer: click, Ctrl-click (Cmd-click on macOS) and
  Shift-click.
  Space adds or removes the focused node.
  They return a list of IDs.
* Added ``disabled`` to :py:func:`tree_select` and :py:func:`tree_checkbox`.
  The user can't change the value, but can still open and close nodes.
* Added ``disable_select`` to :py:func:`tree_select` and :py:func:`tree_checkbox`, to disable
  selecting or checking some nodes, like react-arborist's ``disableSelect``: ``True`` for all
  nodes, a key in the node data, or a function of the node.
* Added ``args`` and ``kwargs`` to :py:func:`tree_select` and :py:func:`tree_checkbox`, to pass
  arguments to the ``on_change`` callback.
* :py:func:`tree_select` and :py:func:`tree_checkbox` show a selection assigned to
  ``st.session_state[key]["selection"]`` before they render, e.g. in a callback that changes or
  rejects the user's selection.
* Added ``selection_mode`` and ``cascade`` to :py:func:`tree_checkbox`.
  ``"multi-leaf"`` returns only checked leaves, and ``cascade=False`` checks each node on its own.
* The trees show "empty" when they have no node to show, like when ``data`` is empty or
  ``search_term`` matches no node.

API changes
~~~~~~~~~~~

* Renamed ``tree_view()`` to :py:func:`tree_select`.
  The name :py:func:`tree_view` now belongs to a display-only tree, which returns ``None``.
  It has no ``on_change`` and no selection parameters, so most calls written for 0.x raise
  :py:exc:`TypeError`, but ``value = tree_view(data)`` silently gets ``None``.
* :py:func:`tree_select` and :py:func:`tree_checkbox` take a ``label`` as their first argument.
  It's shown above the tree and names it for screen readers.
  Hide it with ``label_visibility``, and add a tooltip next to it with ``help``.
  The arguments after ``data`` are keyword-only.
* Replaced ``select_internal_nodes`` with ``selection_mode`` in :py:func:`tree_select`:
  ``"single-leaf"`` (the default) or ``"single-node"`` instead of ``False`` or ``True``.
* Replaced ``selection`` with ``default`` in :py:func:`tree_select`.
  It only sets the starting selection: changing it on a later rerun doesn't change the selection
  of a widget with a ``key``.
* :py:func:`tree_select` returns the selected node's ID instead of its data.
* Replaced ``checked`` with ``default`` in :py:func:`tree_checkbox`.
* With a ``key``, ``st.session_state[key]`` holds a dict instead of the value itself.
  It has the list of selected or checked IDs under ``"selection"``, in every ``selection_mode``.
  The functions still return the value itself.
* Node IDs must be strings.
  :py:func:`tree_select` and :py:func:`tree_checkbox` raise :py:exc:`ValueError` if a node has
  no ID, an empty ID, or the same ID as another node.
  They raise :py:exc:`TypeError` if an ID isn't a string or a node's children aren't a list.
* :py:func:`tree_checkbox` returns the checked IDs in tree order instead of alphabetical order.
* When ``data`` changes, :py:func:`tree_checkbox` with a ``key`` keeps its checked nodes that are
  still in ``data``, cascaded again, instead of resetting them to ``default``.
  In ``"multi-node"``, a checked parent also checks the children added to it.
* Internal nodes have a chevron to open or close them, in :py:func:`tree_select` as in
  :py:func:`tree_checkbox`.
  With ``selection_mode="single-node"``, the chevron replaces the icon as the control to open or
  close a node, clicking anywhere in the row selects it, and double-clicking the row also opens or
  closes it.
* :py:func:`tree_select` raises :py:exc:`ValueError` if ``default`` is an internal node and
  ``selection_mode`` is ``"single-leaf"``, instead of selecting it.
* :py:func:`tree_select` and :py:func:`tree_checkbox` raise :py:exc:`ValueError` if ``default`` has
  an ID that isn't in ``data``, instead of ignoring it.
* ``width`` and ``height`` take new values.
  ``width`` is ``"stretch"`` (the new default) or pixels, up to the width of the parent container,
  instead of a CSS width.
  ``height`` is ``"auto"`` (the new default, the visible rows up to ten rows), ``"content"``,
  ``"stretch"`` or pixels, which include the label.

Dependencies
~~~~~~~~~~~~

* Requires Streamlit 1.52.0 or later and Python 3.10 or later.
* Added support for Python 3.14.
* The frontend, bundled in the package, changed its dependencies:

  * Replaced ``streamlit-component-lib`` with ``@streamlit/component-v2-lib`` 0.2.
  * Removed ``material-symbols``.
    Material icons use the font that Streamlit loads in the app page.
  * Added ``@floating-ui/react-dom`` 2.1, to place the ``help`` tooltip, and ``color2k`` 2.2, to
    derive the tree's colors from the app theme.

Bug fixes
~~~~~~~~~

* Fixed :py:func:`tree_select` and :py:func:`tree_checkbox` showing empty labels for nodes without a
  ``name`` when ``id_accessor`` isn't ``"id"``.
* Fixed :py:func:`tree_select` returning ``None`` on the first run when ``default`` is set.
* Fixed :py:func:`tree_select` dropping the selected nodes that aren't visible from its value, like
  a ``default`` inside a closed node, or nodes hidden by ``search_term``.
* Fixed :py:func:`tree_checkbox` returning ``default`` as passed on the first run, without the
  cascaded IDs.
* Fixed :py:func:`tree_select` and :py:func:`tree_checkbox` rerunning the app once after they load.
* Fixed :py:func:`tree_select` and :py:func:`tree_checkbox` without a ``key`` losing their
  selection when ``search_term``, ``icons``, a size, ``disabled`` or ``label_visibility`` changes.
  They get a key generated from the arguments that define them, which ``st.session_state`` shows.
  Two widgets with the same values for these need different keys, even if one is in the sidebar
  or they're in different forms.
* Fixed ``search_term`` matching nodes by any value in their data, like their ID or the keys of
  their children, instead of only by their displayed name.
* Fixed ``icons`` taking ``"spinner"`` and showing it as text.
  It raises an error, like other invalid icons.
* Fixed Space on an internal row of :py:func:`tree_checkbox` also opening or closing it.
* Fixed Space on an internal node of :py:func:`tree_select` opening or closing it when internal
  nodes can be selected, instead of selecting it like a click.
* Fixed clicking a checkbox of :py:func:`tree_checkbox` or an open/close chevron not focusing its
  row, so the keyboard kept acting on the row clicked before, e.g. Space toggled that row.
  Double-clicking a checkbox also checks it and opens or closes the node, like double-clicking its
  row, instead of leaving it unchanged.
* Fixed checking a node of :py:func:`tree_checkbox` also checking the disabled nodes two or more
  levels below it.
* Fixed clicking a parent of disabled nodes in :py:func:`tree_checkbox` always checking its other
  children, so it couldn't uncheck them, and drawing its indeterminate mark on an unchecked box.
* Fixed the hover color of :py:func:`tree_checkbox`'s open/close chevron not following the app
  theme, e.g. in dark mode.
* Fixed screen readers announcing the checkboxes of :py:func:`tree_checkbox` as "Toggle" and the
  node's ID, instead of the label that its row shows.
* Fixed :py:func:`tree_checkbox`'s checkboxes looking different from ``st.checkbox``.
  Their unchecked border and background, hover color, check and indeterminate marks, and
  transitions now match it, in light and dark themes.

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
  parent/child semantics.

Version 0.3.0 (2026-02-11)
--------------------------

Enhancements
~~~~~~~~~~~~

* Added support to select internal nodes in ``tree_view()``.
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
