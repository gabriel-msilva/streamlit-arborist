import functools
import hashlib
import json
import threading
import uuid
from collections.abc import Callable, Iterable, Mapping
from textwrap import dedent
from typing import Literal, overload

import streamlit as st
import streamlit.components.v2
from streamlit.elements.lib.layout_utils import validate_height, validate_width
from streamlit.elements.lib.policies import maybe_raise_label_warnings
from streamlit.elements.lib.utils import Key
from streamlit.runtime.state import WidgetArgs, WidgetCallback, WidgetKwargs

from streamlit_arborist._cascade import cascade_checked, find_indeterminate
from streamlit_arborist._disable_select import find_unselectable
from streamlit_arborist._validation import (
    index_nodes,
    normalize_default,
    normalize_icons,
    validate_selection,
    validate_selection_mode,
)
from streamlit_arborist._version import get_version_dict

__version__ = get_version_dict()["version"]


@functools.cache
def _get_component():
    # Streamlit finds the assets with the manifest in `streamlit_arborist/pyproject.toml`
    # only while its runtime is running, so registering at import time would fail.
    return streamlit.components.v2.component(
        "streamlit-arborist.streamlit_arborist",
        html='<div class="react-root"></div>',
        css="index-*.css",
        js="index-*.js",
    )


def tree_view(
    data: list[dict],
    *,
    icons: dict[str, str] | None = None,
    # Sizes
    row_height: int = 24,
    width: int | Literal["stretch"] = "stretch",
    height: int | Literal["auto", "content", "stretch"] = "auto",
    indent: int = 24,
    overscan_count: int = 1,
    padding_top: int | None = None,
    padding_bottom: int | None = None,
    padding: int | None = None,
    # Config
    children_accessor: str = "children",
    id_accessor: str = "id",
    open_by_default: bool = True,
    initial_open_state: dict[str, bool] | None = None,
    # Search
    search_term: str | None = None,
    # Streamlit
    key: Key | None = None,
) -> None:
    """
    Display a tree.

    The user can open and close its nodes, but not select them.
    To let the user select nodes, use :py:func:`tree_select` or :py:func:`tree_checkbox`.

    Parameters
    ----------
    data : list of dict
        A list of dictionaries representing the tree data.
        Each dictionary must have an `id` key with a unique, non-empty string.
        Optional keys are `name` for display (otherwise uses `id`), and `children` for
        child nodes.

        Passing different `data` on a rerun updates the tree.
        With a `key`, nodes keep their open/closed state as long as their ID does not change.
        Without one, the tree starts over.

    icons : dict, optional
        A dict of keys ``"open"``, ``"closed"``, and ``"leaf"`` with string values
        representing the icons to use for open internal nodes, closed internal nodes,
        and leaf nodes, respectively.

        The following options are valid values:

        * A single-character emoji.
          For example, you can set ``icons={"open": "🔓", "closed": "🔒", "leaf": "🍀"}``.
          Emoji short codes are not supported.

        * An icon from the Material Symbols library (rounded style) in the format
          ``":material/icon_name:"`` where `icon_name` is the name of the icon in
          snake case.

    row_height : int, default 24
        Height of each row in pixels.

    width : "stretch" or int, default "stretch"
        The width of the tree:

        - ``"stretch"``: The width of the parent container.
        - An integer: The width in pixels, up to the width of the parent container.

    height : "auto", "content", "stretch" or int, default "auto"
        The height of the tree.
        It scrolls when its height doesn't fit all the visible rows.

        - ``"auto"``: The height of the visible rows, up to ten rows.
        - ``"content"``: The height of the visible rows, up to 10,000 pixels.
          The tree renders every row within its height, so the cap keeps large trees fast.
        - ``"stretch"``: The height of the parent container, with at least three rows.
        - An integer: The height in pixels, including the label, if any.

    indent : int, default 24
        Node indentation in pixels.

    overscan_count : int, default 1
        Number of additional rows rendered outside the visible viewport to ensure smooth
        scrolling and better performance.

    padding_top : int, optional
        Space between the tree and its top border, in pixels.

    padding_bottom : int, optional
        Space between the tree and its bottom border, in pixels.

    padding : int, optional
        Space between the tree and its top/bottom borders, in pixels.
        Overrides both `padding_top` and `padding_bottom`.

    children_accessor : str, default "children"
        The children key in the tree data.

    id_accessor : str, default "id"
        The ID key in the tree data.

    open_by_default : bool, default True
        Whether all nodes should be open when rendered.

    initial_open_state : dict[str, bool], optional
        A dict of node ID keys and bool values indicating whether the node is open
        (`True`) or closed (`False`) when rendered.

    search_term : str, optional
        Only show nodes whose displayed name contains `search_term`, ignoring case.
        If a child matches, all its parents also match.
        Internal nodes are opened when filtering.

    key : str, optional
        An optional string or integer to use as the unique key for the element.
        If this is omitted, a key is generated from `data`, `id_accessor` and
        `children_accessor`, so changing other arguments, like `search_term`, keeps the open
        nodes.
        Unlike the keys of Streamlit's elements, the generated key is shown in
        ``st.session_state``.
        Two trees with the same data need different keys, even if one is in the sidebar or
        they're in different forms.

    Raises
    ------
    ValueError
        If a node has no ID, an empty ID, or the same ID as another node.
    TypeError
        If a node ID isn't a string, or a node's children aren't a list or tuple.
    StreamlitAPIException
        If `width`, `height` or `icons` has an invalid value.

    Examples
    --------
    >>> from streamlit_arborist import tree_view
    >>> tree_view(
    ...     [
    ...         {
    ...             "id": "1",
    ...             "name": "Parent",
    ...             "children": [{"id": "1.1", "name": "Child"}],
    ...         }
    ...     ]
    ... )
    """
    validate_width(width)
    validate_height(height, allow_content=True, additional_allowed=["auto"])

    index_nodes(data, id_accessor, children_accessor)

    if key is None:
        key = _generate_key(
            "view",
            {
                "data": data,
                "id_accessor": id_accessor,
                "children_accessor": children_accessor,
            },
        )

    _get_component()(
        data={
            "widget": "view",
            "data": data,
            "icons": normalize_icons(icons or {}),
            # Sizes
            "row_height": row_height,
            "height": height,
            "indent": indent,
            "overscan_count": overscan_count,
            "padding_top": padding_top,
            "padding_bottom": padding_bottom,
            "padding": padding,
            # Config
            "children_accessor": children_accessor,
            "id_accessor": id_accessor,
            "open_by_default": open_by_default,
            "initial_open_state": initial_open_state,
            # Search
            "search_term": search_term,
        },
        # Streamlit
        key=key,
        width=width,
        # The frontend sizes the tree to its rows.
        height="content" if height in ("auto", "content") else height,
    )


@overload
def tree_select(
    label: str,
    data: list[dict],
    *,
    icons: dict[str, str] | None = None,
    # Sizes
    row_height: int = 24,
    width: int | Literal["stretch"] = "stretch",
    height: int | Literal["auto", "content", "stretch"] = "auto",
    indent: int = 24,
    overscan_count: int = 1,
    padding_top: int | None = None,
    padding_bottom: int | None = None,
    padding: int | None = None,
    # Config
    children_accessor: str = "children",
    id_accessor: str = "id",
    open_by_default: bool = True,
    # Selection
    selection_mode: Literal["single-leaf", "single-node"] = "single-leaf",
    default: str | None = None,
    disable_select: bool | str | Callable[[dict], bool] = False,
    initial_open_state: dict[str, bool] | None = None,
    # Search
    search_term: str | None = None,
    # Streamlit
    key: Key | None = None,
    help: str | None = None,
    on_change: WidgetCallback | None = None,
    args: WidgetArgs | None = None,
    kwargs: WidgetKwargs | None = None,
    disabled: bool = False,
    label_visibility: Literal["visible", "hidden", "collapsed"] = "visible",
) -> str | None: ...


@overload
def tree_select(
    label: str,
    data: list[dict],
    *,
    icons: dict[str, str] | None = None,
    # Sizes
    row_height: int = 24,
    width: int | Literal["stretch"] = "stretch",
    height: int | Literal["auto", "content", "stretch"] = "auto",
    indent: int = 24,
    overscan_count: int = 1,
    padding_top: int | None = None,
    padding_bottom: int | None = None,
    padding: int | None = None,
    # Config
    children_accessor: str = "children",
    id_accessor: str = "id",
    open_by_default: bool = True,
    # Selection
    selection_mode: Literal["multi-leaf", "multi-node"],
    default: str | Iterable[str] | None = None,
    disable_select: bool | str | Callable[[dict], bool] = False,
    initial_open_state: dict[str, bool] | None = None,
    # Search
    search_term: str | None = None,
    # Streamlit
    key: Key | None = None,
    help: str | None = None,
    on_change: WidgetCallback | None = None,
    args: WidgetArgs | None = None,
    kwargs: WidgetKwargs | None = None,
    disabled: bool = False,
    label_visibility: Literal["visible", "hidden", "collapsed"] = "visible",
) -> list[str]: ...


@overload
def tree_select(
    label: str,
    data: list[dict],
    *,
    icons: dict[str, str] | None = None,
    # Sizes
    row_height: int = 24,
    width: int | Literal["stretch"] = "stretch",
    height: int | Literal["auto", "content", "stretch"] = "auto",
    indent: int = 24,
    overscan_count: int = 1,
    padding_top: int | None = None,
    padding_bottom: int | None = None,
    padding: int | None = None,
    # Config
    children_accessor: str = "children",
    id_accessor: str = "id",
    open_by_default: bool = True,
    # Selection
    selection_mode: Literal["single-leaf", "single-node", "multi-leaf", "multi-node"],
    default: str | Iterable[str] | None = None,
    disable_select: bool | str | Callable[[dict], bool] = False,
    initial_open_state: dict[str, bool] | None = None,
    # Search
    search_term: str | None = None,
    # Streamlit
    key: Key | None = None,
    help: str | None = None,
    on_change: WidgetCallback | None = None,
    args: WidgetArgs | None = None,
    kwargs: WidgetKwargs | None = None,
    disabled: bool = False,
    label_visibility: Literal["visible", "hidden", "collapsed"] = "visible",
) -> str | list[str] | None: ...


# See `TreeProps` type in the react-arborist package:
# https://github.com/brimdata/react-arborist/blob/v3.4.0/packages/react-arborist/src/types/tree-props.ts
def tree_select(
    label: str,
    data: list[dict],
    *,
    icons: dict[str, str] | None = None,
    # Sizes
    row_height: int = 24,
    width: int | Literal["stretch"] = "stretch",
    height: int | Literal["auto", "content", "stretch"] = "auto",
    indent: int = 24,
    overscan_count: int = 1,
    padding_top: int | None = None,
    padding_bottom: int | None = None,
    padding: int | None = None,
    # Config
    children_accessor: str = "children",
    id_accessor: str = "id",
    open_by_default: bool = True,
    # Selection
    selection_mode: Literal[
        "single-leaf", "single-node", "multi-leaf", "multi-node"
    ] = "single-leaf",
    default: str | Iterable[str] | None = None,
    disable_select: bool | str | Callable[[dict], bool] = False,
    initial_open_state: dict[str, bool] | None = None,
    # Search
    search_term: str | None = None,
    # Streamlit
    key: Key | None = None,
    help: str | None = None,  # noqa: A002
    on_change: WidgetCallback | None = None,
    args: WidgetArgs | None = None,
    kwargs: WidgetKwargs | None = None,
    disabled: bool = False,
    label_visibility: Literal["visible", "hidden", "collapsed"] = "visible",
) -> str | list[str] | None:
    """
    Display a tree to select a node.

    Parameters
    ----------
    label : str
        A short label explaining to the user what the tree is for.
        It's shown above the tree and names the tree for screen readers.

    data : list of dict
        A list of dictionaries representing the tree data.
        Each dictionary must have an `id` key with a unique, non-empty string.
        Optional keys are `name` for display (otherwise uses `id`), and `children` for
        child nodes.

        Passing different `data` on a rerun updates the tree.
        With a `key`, nodes keep their open/closed state as long as their ID does not change.
        Without one, the tree starts over.

    icons : dict, optional
        A dict of keys ``"open"``, ``"closed"``, and ``"leaf"`` with string values
        representing the icons to use for open internal nodes, closed internal nodes,
        and leaf nodes, respectively.

        The following options are valid values:

        * A single-character emoji.
          For example, you can set ``icons={"open": "🔓", "closed": "🔒", "leaf": "🍀"}``.
          Emoji short codes are not supported.

        * An icon from the Material Symbols library (rounded style) in the format
          ``":material/icon_name:"`` where `icon_name` is the name of the icon in
          snake case.

    row_height : int, default 24
        Height of each row in pixels.

    width : "stretch" or int, default "stretch"
        The width of the tree:

        - ``"stretch"``: The width of the parent container.
        - An integer: The width in pixels, up to the width of the parent container.

    height : "auto", "content", "stretch" or int, default "auto"
        The height of the tree.
        It scrolls when its height doesn't fit all the visible rows.

        - ``"auto"``: The height of the visible rows, up to ten rows.
        - ``"content"``: The height of the visible rows, up to 10,000 pixels.
          The tree renders every row within its height, so the cap keeps large trees fast.
        - ``"stretch"``: The height of the parent container, with at least three rows.
        - An integer: The height in pixels, including the label, if any.

    indent : int, default 24
        Node indentation in pixels.

    overscan_count : int, default 1
        Number of additional rows rendered outside the visible viewport to ensure smooth
        scrolling and better performance.

    padding_top : int, optional
        Space between the tree and its top border, in pixels.

    padding_bottom : int, optional
        Space between the tree and its bottom border, in pixels.

    padding : int, optional
        Space between the tree and its top/bottom borders, in pixels.
        Overrides both `padding_top` and `padding_bottom`.

    children_accessor : str, default "children"
        The children key in the tree data.

    id_accessor : str, default "id"
        The ID key in the tree data.

    open_by_default : bool, default True
        Whether all nodes should be open when rendered.

    selection_mode : {"single-leaf", "single-node", "multi-leaf", "multi-node"}, default "single-leaf"
        How many nodes the user can select, and which:

        - ``"single-leaf"``: one leaf node.
        - ``"single-node"``: one node, leaf or internal.
        - ``"multi-leaf"``: any number of leaf nodes.
        - ``"multi-node"``: any number of nodes, leaf or internal.

        In the ``-leaf`` modes, clicking an internal node only opens or closes it.
        In the ``-node`` modes, click an internal node's chevron to open or close it, click its
        row to select it, or double-click its row to do both.

        In the ``multi-`` modes, selection works like a file explorer: click to select one node,
        Ctrl-click (Cmd-click on macOS) to add or remove a node, and Shift-click to select a range.

        Space on the focused row works like a click, or like a Ctrl-click in the ``multi-`` modes.

    default : str or list of str, optional
        The ID of the node to select when the widget first renders, or a list of IDs or one ID
        in the ``multi-`` modes.
        The nodes must be in `data`, and be leaves unless `selection_mode` is a ``-node`` mode.
        Changing it doesn't change the selection of a widget with a `key`.
        To change the selection, assign ``st.session_state[key]["selection"]`` before the
        widget renders, e.g. in a callback.

    disable_select : bool, str or callable, default False
        The nodes that the user can't select, like react-arborist's ``disableSelect``:

        - ``True`` for all nodes.
        - A key in the node data, like ``"locked"``, for the nodes with a truthy value under it.
        - A function of the node data for the nodes it returns ``True`` for.

        They look faded.
        The user can't select them, and ``default`` can't include them.

    initial_open_state : dict[str, bool], optional
        A dict of node ID keys and bool values indicating whether the node is open
        (`True`) or closed (`False`) when rendered.

    search_term : str, optional
        Only show nodes whose displayed name contains `search_term`, ignoring case.
        If a child matches, all its parents also match.
        Internal nodes are opened when filtering.

    key : str, optional
        An optional string or integer to use as the unique key for the widget.
        If this is omitted, a key is generated from `label`, `data`, `id_accessor`,
        `children_accessor`, `selection_mode`, `default`, `disable_select` and `help`.
        Changing them starts the widget over, while changing other arguments, like
        `search_term`, keeps its selection.
        Unlike the keys of Streamlit's widgets, the generated key is shown in
        ``st.session_state``, and two widgets with the same values for these need different
        keys, even if one is in the sidebar or they're in different forms.
        Multiple widgets of the same type may not share the same key.

    help : str, optional
        A tooltip that gets displayed next to the widget label.
        It's only displayed when ``label_visibility="visible"``.
        If this is ``None`` (default), no tooltip is displayed.

        Unlike the tooltips of Streamlit's widgets, it's plain text, without Markdown.

    on_change : callable, optional
        An optional callback invoked when the value of this widget changes.

    args : list or tuple, optional
        An optional list or tuple of args to pass to the callback.

    kwargs : dict, optional
        An optional dict of kwargs to pass to the callback.

    disabled : bool, default False
        An optional boolean that disables the widget if set to ``True``.
        The user can't change its value, but can still open and close nodes and see the help
        tooltip.

    label_visibility : {"visible", "hidden", "collapsed"}, default "visible"
        The visibility of the label.
        The default is ``"visible"``.
        If this is ``"hidden"``, an empty spacer is displayed instead of the label, which can
        help keep the widget aligned with other widgets.
        If this is ``"collapsed"``, no label or spacer is displayed.

    Returns
    -------
    str, list of str or None
        In the ``single-`` modes, the ID of the selected node, or `None` if no node is selected.
        In the ``multi-`` modes, the IDs of the selected nodes, in tree order.

    Raises
    ------
    ValueError
        If a node has no ID, an empty ID, or the same ID as another node.
        If `selection_mode` isn't one of its values.
        If `default` has an ID that isn't in `data`, an internal node in a ``-leaf`` mode, or a
        node that `disable_select` disables.
    TypeError
        If a node ID isn't a string, or a node's children aren't a list or tuple.
        If `default` is a list in the ``single-`` modes.
        If ``st.session_state[key]`` isn't a dict with a list of IDs under ``"selection"``.
    StreamlitAPIException
        If `width`, `height`, `icons` or `label_visibility` has an invalid value.

    Examples
    --------
    The data should be a list of dictionaries, where each dictionary represents a node
    in the tree.
    Each node should have the following keys:

    * ``id``: unique string (required)
    * ``name``: string to display (optional), and
    * ``children``: list of nested nodes (optional)

    Nodes without ``children`` key are considered leafs.

    >>> data = [
    ...     {
    ...         "id": "1",
    ...         "name": "Parent 1",
    ...         "children": [
    ...             {"id": "1.1", "name": "Child 1"},
    ...             {"id": "1.2", "name": "Child 2"}
    ...         ]
    ...     },
    ...     {
    ...         "id": "2",
    ...         "name": "Parent 2",
    ...         "children": [
    ...             {"id": "2.1", "name": "Child 3"},
    ...             {"id": "2.2", "name": "Child 4"}
    ...         ]
    ...     }
    ... ]

    >>> from streamlit_arborist import tree_select
    >>> tree_select("Select a node", data)
    """
    maybe_raise_label_warnings(label, label_visibility)

    validate_width(width)
    validate_height(height, allow_content=True, additional_allowed=["auto"])
    validate_selection_mode(
        selection_mode, ("single-leaf", "single-node", "multi-leaf", "multi-node")
    )

    nodes_by_id = index_nodes(data, id_accessor, children_accessor)
    is_multi = selection_mode.startswith("multi-")
    default_ids = normalize_default(default, is_multi, nodes_by_id)

    unselectable_ids = find_unselectable(
        data, disable_select, id_accessor, children_accessor, include_descendants=False
    )

    for node_id in default_ids:
        validate_selection(node_id, nodes_by_id, children_accessor, selection_mode)

        # The user couldn't select it.
        if node_id in unselectable_ids:
            raise ValueError(f"Selection {node_id!r} is disabled by `disable_select`.")

    # In tree order, like the frontend sends them.
    default_ids = [node_id for node_id in nodes_by_id if node_id in set(default_ids)]
    unselectable = [node_id for node_id in nodes_by_id if node_id in unselectable_ids]

    if key is None:
        key = _generate_key(
            "select",
            {
                "label": label,
                "data": data,
                "id_accessor": id_accessor,
                "children_accessor": children_accessor,
                "selection_mode": selection_mode,
                "default": default_ids,
                "disable_select": unselectable,
                "help": help,
            },
        )

    # Show a selection that the app assigned through `st.session_state[key]`.
    assigned = _session_selection(key)
    selection = _shown_selection(
        default_ids if assigned is None else assigned,
        nodes_by_id,
        children_accessor,
        selection_mode,
    )

    icons = normalize_icons(icons or {})

    result = _get_component()(
        data={
            "widget": "select",
            "label": label,
            "data": data,
            "icons": icons,
            # Sizes
            "row_height": row_height,
            "height": height,
            "indent": indent,
            "overscan_count": overscan_count,
            "padding_top": padding_top,
            "padding_bottom": padding_bottom,
            "padding": padding,
            # Config
            "children_accessor": children_accessor,
            "id_accessor": id_accessor,
            "open_by_default": open_by_default,
            # Selection
            "selection_mode": selection_mode,
            # The current selection, in tree order
            "selection": selection,
            # In tree order
            "disable_select": unselectable,
            "initial_open_state": initial_open_state,
            # Search
            "search_term": search_term,
            # Streamlit
            "help": None if help is None else dedent(help),
            "disabled": disabled,
            "label_visibility": label_visibility,
            "revision": _revision(key),
        },
        # Streamlit
        key=key,
        width=width,
        # The frontend sizes the tree to its rows.
        height="content" if height in ("auto", "content") else height,
        default={"selection": default_ids},
        on_selection_change=_bind_callback(on_change, args, kwargs, key),
    )

    # The result is empty when there's no script run context.
    # The frontend may not have sent the selection for changed `data` yet, so drop unknown IDs.
    selected_ids = _shown_selection(
        result.get("selection", selection),
        nodes_by_id,
        children_accessor,
        selection_mode,
    )

    if is_multi:
        return selected_ids

    return selected_ids[0] if selected_ids else None


def tree_checkbox(
    label: str,
    data: list[dict],
    *,
    icons: dict[str, str] | None = None,
    # Sizes
    row_height: int = 24,
    width: int | Literal["stretch"] = "stretch",
    height: int | Literal["auto", "content", "stretch"] = "auto",
    indent: int = 24,
    overscan_count: int = 1,
    padding_top: int | None = None,
    padding_bottom: int | None = None,
    padding: int | None = None,
    # Config
    children_accessor: str = "children",
    id_accessor: str = "id",
    open_by_default: bool = True,
    # Selection
    selection_mode: Literal["multi-node", "multi-leaf"] = "multi-node",
    cascade: bool = True,
    default: str | Iterable[str] | None = None,
    disable_select: bool | str | Callable[[dict], bool] = False,
    initial_open_state: dict[str, bool] | None = None,
    # Search
    search_term: str | None = None,
    # Streamlit
    key: Key | None = None,
    help: str | None = None,  # noqa: A002
    on_change: WidgetCallback | None = None,
    args: WidgetArgs | None = None,
    kwargs: WidgetKwargs | None = None,
    disabled: bool = False,
    label_visibility: Literal["visible", "hidden", "collapsed"] = "visible",
) -> list[str]:
    """
    Display a tree with a checkbox on each node.

    By default, checking a parent also checks all its children, and unchecking it does the
    inverse.
    A parent whose children are only partially checked renders as **indeterminate**.

    Parameters
    ----------
    label : str
        A short label explaining to the user what the tree is for.
        It's shown above the tree and names the tree for screen readers.

    data : list of dict
        A list of dictionaries representing the tree data.
        Each dictionary must have an `id` key with a unique, non-empty string.
        Optional keys are `name` for display (otherwise uses `id`), and `children` for
        child nodes.

        Passing different `data` on a rerun updates the tree.
        With a `key`, nodes keep their open/closed state as long as their ID does not change.
        Without one, the tree starts over.

    icons : dict, optional
        A dict of keys ``"open"``, ``"closed"``, and ``"leaf"`` with string values
        representing the icons to use for open internal nodes, closed internal nodes,
        and leaf nodes, respectively.

        The following options are valid values:

        * A single-character emoji.
          For example, you can set ``icons={"open": "🔓", "closed": "🔒", "leaf": "🍀"}``.
          Emoji short codes are not supported.

        * An icon from the Material Symbols library (rounded style) in the format
          ``":material/icon_name:"`` where `icon_name` is the name of the icon in
          snake case.

    row_height : int, default 24
        Height of each row in pixels.

    width : "stretch" or int, default "stretch"
        The width of the tree:

        - ``"stretch"``: The width of the parent container.
        - An integer: The width in pixels, up to the width of the parent container.

    height : "auto", "content", "stretch" or int, default "auto"
        The height of the tree.
        It scrolls when its height doesn't fit all the visible rows.

        - ``"auto"``: The height of the visible rows, up to ten rows.
        - ``"content"``: The height of the visible rows, up to 10,000 pixels.
          The tree renders every row within its height, so the cap keeps large trees fast.
        - ``"stretch"``: The height of the parent container, with at least three rows.
        - An integer: The height in pixels, including the label, if any.

    indent : int, default 24
        Node indentation in pixels.

    overscan_count : int, default 1
        Number of additional rows rendered outside the visible viewport to ensure smooth
        scrolling and better performance.

    padding_top : int, optional
        Space between the tree and its top border, in pixels.

    padding_bottom : int, optional
        Space between the tree and its bottom border, in pixels.

    padding : int, optional
        Space between the tree and its top/bottom borders, in pixels.
        Overrides both `padding_top` and `padding_bottom`.

    children_accessor : str, default "children"
        The children key in the tree data.

    id_accessor : str, default "id"
        The ID key in the tree data.

    open_by_default : bool, default True
        Whether all nodes should be open when rendered.

    selection_mode : {"multi-node", "multi-leaf"}, default "multi-node"
        Which checked nodes the component returns:

        - ``"multi-node"``: every checked node, leaf or internal.
        - ``"multi-leaf"``: only checked leaf nodes.
          Without `cascade`, internal nodes have no checkbox.
          Nor do internal nodes without leaves below them, like empty ones.

    cascade : bool, default True
        Whether checking or unchecking a node also checks or unchecks all its children, and
        checks a parent when all its children are checked.
        If False, each node is checked on its own.

    default : str or list of str, optional
        The IDs of the nodes to check when the widget first renders, or one ID, which must be in
        `data`.
        Checking an internal node checks itself *and* all children.

        Changing it doesn't change the checked nodes of a widget with a `key`.
        To change them, assign ``st.session_state[key]["selection"]`` before the widget
        renders, e.g. in a callback.

        When `data` changes, a widget with a `key` cascades its value again, keeping the IDs
        that are still in `data`.
        In ``"multi-node"``, the value includes checked parents, so they also check the
        children added to them.
        In ``"multi-leaf"``, new children start unchecked.

    disable_select : bool, str or callable, default False
        The nodes that the user can't select, like react-arborist's ``disableSelect``:

        - ``True`` for all nodes.
        - A key in the node data, like ``"locked"``, for the nodes with a truthy value under it.
        - A function of the node data for the nodes it returns ``True`` for.

        They look faded.
        The user can't check or uncheck them, but ``default`` can check them.
        With ``cascade=True``, the descendants of a disabled node are disabled too, and checking
        or unchecking an ancestor leaves them as they are.

    initial_open_state : dict[str, bool], optional
        A dict of node ID keys and bool values indicating whether the node is open
        (`True`) or closed (`False`) when rendered.

    search_term : str, optional
        Only show nodes whose displayed name contains `search_term`, ignoring case.
        If a child matches, all its parents also match.
        Internal nodes are opened when filtering.

    key : str, optional
        An optional string or integer to use as the unique key for the widget.
        If this is omitted, a key is generated from `label`, `data`, `id_accessor`,
        `children_accessor`, `selection_mode`, `cascade`, `default`, `disable_select` and `help`.
        Changing them starts the widget over, while changing other arguments, like
        `search_term`, keeps its selection.
        Unlike the keys of Streamlit's widgets, the generated key is shown in
        ``st.session_state``, and two widgets with the same values for these need different
        keys, even if one is in the sidebar or they're in different forms.
        Multiple widgets of the same type may not share the same key.

    help : str, optional
        A tooltip that gets displayed next to the widget label.
        It's only displayed when ``label_visibility="visible"``.
        If this is ``None`` (default), no tooltip is displayed.

        Unlike the tooltips of Streamlit's widgets, it's plain text, without Markdown.

    on_change : callable, optional
        An optional callback invoked when the value of this widget changes.

    args : list or tuple, optional
        An optional list or tuple of args to pass to the callback.

    kwargs : dict, optional
        An optional dict of kwargs to pass to the callback.

    disabled : bool, default False
        An optional boolean that disables the widget if set to ``True``.
        The user can't change its value, but can still open and close nodes and see the help
        tooltip.

    label_visibility : {"visible", "hidden", "collapsed"}, default "visible"
        The visibility of the label.
        The default is ``"visible"``.
        If this is ``"hidden"``, an empty spacer is displayed instead of the label, which can
        help keep the widget aligned with other widgets.
        If this is ``"collapsed"``, no label or spacer is displayed.

    Returns
    -------
    list of str
        The IDs of the checked nodes, in tree order: every checked node in ``"multi-node"``,
        or only leaf nodes in ``"multi-leaf"``.
        Indeterminate nodes are omitted.

    Raises
    ------
    ValueError
        If a node has no ID, an empty ID, or the same ID as another node.
        If `selection_mode` isn't one of its values.
        If `default` has an ID that isn't in `data`, or an internal node in ``"multi-leaf"``
        without `cascade`.
    TypeError
        If a node ID isn't a string, or a node's children aren't a list or tuple.
        If ``st.session_state[key]`` isn't a dict with a list of IDs under ``"selection"``.
    StreamlitAPIException
        If `width`, `height`, `icons` or `label_visibility` has an invalid value.

    Examples
    --------
    >>> from streamlit_arborist import tree_checkbox
    >>> data = [
    ...     {
    ...         "id": "1",
    ...         "name": "Parent 1",
    ...         "children": [
    ...             {"id": "1.1", "name": "Child 1"},
    ...             {"id": "1.2", "name": "Child 2"},
    ...         ],
    ...     }
    ... ]
    >>> tree_checkbox("Check nodes", data)

    Including an internal node in `default` also cascades down to its children:

    >>> tree_checkbox("Check nodes", data, default=["1"])
    ['1', '1.1', '1.2']
    """
    maybe_raise_label_warnings(label, label_visibility)

    validate_width(width)
    validate_height(height, allow_content=True, additional_allowed=["auto"])
    validate_selection_mode(selection_mode, ("multi-node", "multi-leaf"))

    nodes_by_id = index_nodes(data, id_accessor, children_accessor)
    default_ids = normalize_default(default, is_multi=True, nodes_by_id=nodes_by_id)

    # Cascading disables the descendants of disabled nodes.
    unselectable_ids = find_unselectable(
        data,
        disable_select,
        id_accessor,
        children_accessor,
        include_descendants=cascade,
    )

    # Without cascading, internal nodes have no checkbox in `multi-leaf`.
    if not cascade:
        for node_id in default_ids:
            validate_selection(node_id, nodes_by_id, children_accessor, selection_mode)

    unselectable = [node_id for node_id in nodes_by_id if node_id in unselectable_ids]

    def is_leaf(node_id: str) -> bool:
        return nodes_by_id[node_id].get(children_accessor) is None

    def checked_state(node_ids: Iterable[str]) -> tuple[list[str], list[str]]:
        # Without cascading, internal nodes have no checkbox in `multi-leaf`.
        node_ids = set(node_ids)
        node_ids = {
            node_id
            for node_id in nodes_by_id
            if node_id in node_ids
            and (cascade or selection_mode == "multi-node" or is_leaf(node_id))
        }

        if cascade:
            checked_ids = cascade_checked(
                data,
                node_ids,
                id_accessor,
                children_accessor,
                leaves_only=selection_mode == "multi-leaf",
            )

            indeterminate_ids = find_indeterminate(
                data, checked_ids, id_accessor, children_accessor
            )
        else:
            checked_ids, indeterminate_ids = node_ids, set()

        # In tree order, without IDs that aren't in `data`.
        return (
            [node_id for node_id in nodes_by_id if node_id in checked_ids],
            [node_id for node_id in nodes_by_id if node_id in indeterminate_ids],
        )

    # The value has only leaves in `multi-leaf`.
    def value_of(checked: list[str]) -> list[str]:
        return [
            node_id
            for node_id in checked
            if selection_mode == "multi-node" or is_leaf(node_id)
        ]

    default_checked, _ = checked_state(default_ids)

    if key is None:
        key = _generate_key(
            "checkbox",
            {
                "label": label,
                "data": data,
                "id_accessor": id_accessor,
                "children_accessor": children_accessor,
                "selection_mode": selection_mode,
                "cascade": cascade,
                # The checked nodes, in tree order
                "default": default_checked,
                "disable_select": unselectable,
                "help": help,
            },
        )

    # Show a selection that the app assigned through `st.session_state[key]`.
    assigned = _session_selection(key)
    checked, indeterminate = checked_state(
        default_ids if assigned is None else assigned
    )

    icons = normalize_icons(icons or {})

    result = _get_component()(
        data={
            "widget": "checkbox",
            "label": label,
            "data": data,
            "icons": icons,
            # Sizes
            "row_height": row_height,
            "height": height,
            "indent": indent,
            "overscan_count": overscan_count,
            "padding_top": padding_top,
            "padding_bottom": padding_bottom,
            "padding": padding,
            # Config
            "children_accessor": children_accessor,
            "id_accessor": id_accessor,
            "open_by_default": open_by_default,
            # Selection
            "selection_mode": selection_mode,
            "cascade": cascade,
            # The nodes that the current selection checks, in tree order
            "checked": checked,
            "indeterminate": indeterminate,
            # In tree order
            "disable_select": unselectable,
            "initial_open_state": initial_open_state,
            # Search
            "search_term": search_term,
            # Streamlit
            "help": None if help is None else dedent(help),
            "disabled": disabled,
            "label_visibility": label_visibility,
            "revision": _revision(key),
        },
        # Streamlit
        key=key,
        width=width,
        # The frontend sizes the tree to its rows.
        height="content" if height in ("auto", "content") else height,
        default={"selection": value_of(default_checked)},
        on_selection_change=_bind_callback(on_change, args, kwargs, key),
    )

    # The result is empty when there's no script run context.
    # An assigned selection isn't cascaded yet, and the frontend may not have sent the
    # IDs for changed `data` yet.
    result_checked, _ = checked_state(result.get("selection", value_of(checked)))

    return value_of(result_checked)


def _session_selection(key: Key) -> list[str] | None:
    # Native widgets take any value, but the component's state is a dict.
    if str(key) not in st.session_state:
        return None

    state = st.session_state[str(key)]
    selection = state.get("selection") if isinstance(state, Mapping) else None

    if not isinstance(selection, (list, tuple)) or not all(
        isinstance(node_id, str) for node_id in selection
    ):
        raise TypeError(
            f"`st.session_state[{str(key)!r}]` must be a dict with a list of node"
            f' IDs under "selection", like {{"selection": ["a"]}}, not {state!r}.'
        )

    return list(selection)


def _shown_selection(
    node_ids: Iterable[str],
    nodes_by_id: dict[str, dict],
    children_accessor: str,
    selection_mode: str,
) -> list[str]:
    # In tree order, without the IDs that aren't in `data` or that `selection_mode` can't select.
    node_ids = set(node_ids)
    leaves_only = selection_mode.endswith("-leaf")
    shown = [
        node_id
        for node_id, node in nodes_by_id.items()
        if node_id in node_ids
        and not (leaves_only and node.get(children_accessor) is not None)
    ]

    return shown if selection_mode.startswith("multi-") else shown[:1]


def _generate_key(tree: str, identity: dict) -> str:
    # Without a key, Streamlit identifies a component by all its arguments, so changing a
    # display option, like `search_term`, would start the tree over.
    # Like native widgets, only the arguments that define the tree identify it.
    content = json.dumps(identity, sort_keys=True, default=str)
    digest = hashlib.sha256(content.encode()).hexdigest()

    return f"streamlit_arborist-{tree}-{digest[:16]}"


# The keys of the widgets whose `on_change` changed their selection in the current run.
# Streamlit runs callbacks in the script's thread, before the script.
_changed_by_callback = threading.local()


def _keys_changed_by_callback() -> set[str]:
    if not hasattr(_changed_by_callback, "keys"):
        _changed_by_callback.keys = set()

    return _changed_by_callback.keys


def _revision(key: Key) -> str | None:
    # Streamlit only renders the component again when its arguments change, so a selection
    # that `on_change` assigned back to the one Python sent before, like a callback that
    # rejects the user's change, needs a new revision to show.
    # Other runs send `None`, so Streamlit doesn't send unchanged trees again.
    keys = _keys_changed_by_callback()
    if str(key) not in keys:
        return None

    keys.discard(str(key))
    return uuid.uuid4().hex


def _bind_callback(
    on_change: WidgetCallback | None,
    args: WidgetArgs | None,
    kwargs: WidgetKwargs | None,
    key: Key,
) -> Callable[[], None]:
    if on_change is None:
        return _noop

    def callback() -> None:
        before = _session_selection(key)

        # Like Streamlit, unpack the arguments only when calling the callback.
        on_change(*(args or ()), **(kwargs or {}))

        if _session_selection(key) != before:
            _keys_changed_by_callback().add(str(key))

    return callback


def _noop() -> None:
    pass
