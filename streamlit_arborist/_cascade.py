from collections.abc import Iterable


def cascade_checked(
    data: list[dict],
    checked: Iterable[str],
    id_accessor: str,
    children_accessor: str,
) -> set[str]:
    checked = set(checked)
    result: set[str] = set()

    def visit(node: dict, is_ancestor_checked: bool) -> bool:
        is_checked = is_ancestor_checked or node[id_accessor] in checked

        # A list, not a generator, so `all()` doesn't skip the remaining children.
        children = node.get(children_accessor) or []
        are_children_checked = [visit(child, is_checked) for child in children]

        if is_checked or (are_children_checked and all(are_children_checked)):
            result.add(node[id_accessor])
            return True

        return False

    for node in data:
        visit(node, False)

    return result


def find_indeterminate(
    data: list[dict],
    checked: set[str],
    id_accessor: str,
    children_accessor: str,
) -> set[str]:
    result: set[str] = set()

    def visit(node: dict) -> bool:
        # A list, not a generator, so `any()` doesn't skip the remaining children.
        children = node.get(children_accessor) or []
        has_checked_descendant = any([visit(child) for child in children])

        node_id = node[id_accessor]
        if has_checked_descendant and node_id not in checked:
            result.add(node_id)

        return has_checked_descendant or node_id in checked

    for node in data:
        visit(node)

    return result
