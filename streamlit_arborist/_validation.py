import reprlib
from collections.abc import Iterable

from streamlit.errors import StreamlitAPIException
from streamlit.string_util import validate_icon_or_emoji


def index_nodes(
    data: list[dict], id_accessor: str, children_accessor: str
) -> dict[str, dict]:
    nodes_by_id: dict[str, dict] = {}

    def visit(nodes: list[dict]) -> None:
        for node in nodes:
            if id_accessor not in node:
                raise ValueError(
                    f"Node has no {id_accessor!r} key: {reprlib.repr(node)}"
                )

            node_id = node[id_accessor]

            # react-arborist only supports string IDs
            # e.g. `selection` never matches a number, and ID `0` throws.
            if not isinstance(node_id, str):
                raise TypeError(
                    f"Node ID {node_id!r} must be a string, not {type(node_id).__name__}."
                )

            if not node_id:
                raise ValueError(
                    f"Node has an empty {id_accessor!r}: {reprlib.repr(node)}"
                )

            if node_id in nodes_by_id:
                raise ValueError(f"Duplicate node ID {node_id!r}.")

            nodes_by_id[node_id] = node
            children = node.get(children_accessor)

            # Tuples are serialized as JSON arrays too
            if children is not None and not isinstance(children, (list, tuple)):
                raise TypeError(
                    f"The {children_accessor!r} of node {node_id!r} must be a list or tuple,"
                    f" not {type(children).__name__}."
                )

            visit(children or [])

    visit(data)

    return nodes_by_id


def validate_selection_mode(selection_mode: str, valid: tuple[str, ...]) -> None:
    if selection_mode not in valid:
        raise ValueError(
            f"Invalid `selection_mode`: {selection_mode!r}."
            f" Use one of {', '.join(map(repr, valid))}."
        )


def normalize_default(
    default: str | Iterable[str] | None,
    is_multi: bool,
    nodes_by_id: dict[str, dict],
) -> list[str]:
    if default is None:
        return []

    # Like `st.multiselect` and `st.pills`, one ID in the `multi-` modes too
    if isinstance(default, str):
        node_ids = [default]
    elif is_multi:
        node_ids = list(default)
    else:
        raise TypeError(
            f"In the `single-` modes, `default` must be one ID, not {type(default).__name__}."
        )

    # Like `st.multiselect` and `st.pills`
    for node_id in node_ids:
        if node_id not in nodes_by_id:
            raise ValueError(f"Selection {node_id!r} is not in `data`.")

    return node_ids


def validate_selection(
    selection: str | None,
    nodes_by_id: dict[str, dict],
    children_accessor: str,
    selection_mode: str,
) -> None:
    node = nodes_by_id.get(selection) if selection is not None else None

    # react-arborist considers a node with a children list internal, even an empty one.
    is_internal = node is not None and node.get(children_accessor) is not None

    if is_internal and not selection_mode.endswith("-node"):
        raise ValueError(
            f"Selection {selection!r} is an internal node."
            f' Use `selection_mode="{selection_mode.replace("-leaf", "-node")}"` to select it.'
        )


def normalize_icons(icons: dict[str, str]) -> dict[str, str]:
    result = {}

    for key in ("open", "closed", "leaf"):
        value = icons.get(key) or None  # `None` over empty string

        # Streamlit also takes "spinner" for the icon of some elements, like `st.info`.
        if value == "spinner":
            raise StreamlitAPIException(
                f'The value "{value}" is not a valid icon for `{key}`.'
                " Use an emoji or a Material Symbols icon."
            )

        result[key] = validate_icon_or_emoji(value)

    return result
