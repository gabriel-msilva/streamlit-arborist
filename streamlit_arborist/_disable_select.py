from collections.abc import Callable


def find_unselectable(
    data: list[dict],
    disable_select: bool | str | Callable[[dict], bool],
    id_accessor: str,
    children_accessor: str,
    *,
    include_descendants: bool,
) -> set[str]:
    # Like react-arborist's `disableSelect`:
    # All nodes or none, a key in the node data, or a function of it.
    def is_unselectable(node: dict) -> bool:
        if isinstance(disable_select, bool):
            return disable_select

        if isinstance(disable_select, str):
            return bool(node.get(disable_select))

        return bool(disable_select(node))

    result: set[str] = set()

    def visit(nodes: list[dict], is_ancestor_unselectable: bool) -> None:
        for node in nodes:
            unselectable = is_ancestor_unselectable or is_unselectable(node)
            if unselectable:
                result.add(node[id_accessor])

            visit(
                node.get(children_accessor) or [],
                include_descendants and unselectable,
            )

    visit(data, False)

    return result
