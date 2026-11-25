import reprlib

from streamlit.string_util import validate_icon_or_emoji


def validate_data(data: list[dict], id_accessor: str, children_accessor: str) -> None:
    """Raise if a node has no ID, two nodes share an ID, or children aren't a list."""
    seen: set[str] = set()

    def visit(nodes: list[dict]) -> None:
        for node in nodes:
            raw_id = node.get(id_accessor)
            if raw_id is None or raw_id == "":
                raise ValueError(
                    f"Node {reprlib.repr(node)} has no {id_accessor!r} key."
                )

            node_id = str(raw_id)
            if node_id in seen:
                raise ValueError(f"Duplicate node ID {node_id!r}.")

            seen.add(node_id)

            children = node.get(children_accessor)
            if children is not None and not isinstance(children, list):
                raise TypeError(
                    f"The {children_accessor!r} of node {node_id!r} must be a list,"
                    f" not {type(children).__name__}."
                )

            visit(children or [])

    visit(data)


def normalize_icons(icons: dict) -> dict:
    result = {}

    for key in ("open", "closed", "leaf"):
        value = icons.get(key) or None  # `None` over empty string
        result[key] = validate_icon_or_emoji(value)

    return result
