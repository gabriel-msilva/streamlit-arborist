import clsx from "clsx"
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react"
import { NodeApi, NodeRendererProps, Tree, TreeApi } from "react-arborist"

import { CheckboxArgs, Icons, NodeData } from "./args"
import {
  arraysEqual,
  Chevron,
  EmptyMessage,
  ComponentProps,
  inTreeOrder,
  NO_ICONS,
  nodeLabel,
  renderIcon,
  useSharedTreeProps,
  useStableValue,
  useSyncedState,
} from "./shared"
import { useTreeHeight } from "./size"
import {
  labelVisibilityArgToEnum,
  WidgetLabel,
  WidgetLabelHelpIcon,
} from "./WidgetLabel"
import styles from "./arborist.module.css"

// What the rows need from the arguments, and their checked state.
// A context, so react-arborist gets the same row component on every render: it renders rows
// with it as a component type, and rebuilds its whole node index when any prop changes.
interface RowState {
  icons: Icons
  isNodeDisabled: (id: string) => boolean
  hasCheckbox: (node: NodeApi<NodeData>) => boolean
  checked: Set<string>
  indeterminate: Set<string>
  toggleNode: (node: NodeApi<NodeData>) => void
}

const RowContext = createContext<RowState>({
  icons: NO_ICONS,
  isNodeDisabled: () => false,
  hasCheckbox: () => true,
  checked: new Set(),
  indeterminate: new Set(),
  toggleNode: () => {},
})

function TreeCheckbox({
  args,
  setStateValue,
}: ComponentProps<CheckboxArgs>): React.ReactElement {
  const data = useStableValue(args.data)
  const icons = useStableValue(args.icons)
  const treeProps = useSharedTreeProps(args)
  const cascade = args.cascade
  const leavesOnly = args.selection_mode === "multi-leaf"

  // Like Streamlit's disabled widgets, the value can't change, but nodes still open and close.
  const disabled = args.disabled

  // Python finds the nodes that `disable_select` disables, with their descendants when
  // cascading.
  const disableSelect = useStableValue(args.disable_select)
  const unselectableIds = useMemo(() => new Set(disableSelect), [disableSelect])
  const isNodeDisabled = useCallback(
    (id: string) => disabled || unselectableIds.has(id),
    [disabled, unselectableIds],
  )

  // In `multi-leaf`, checking an internal node without leaves below it would select nothing,
  // so cascading ignores it.
  const idAccessor = args.id_accessor
  const childrenAccessor = args.children_accessor
  const leaflessIds = useMemo(
    () =>
      leavesOnly && cascade
        ? findLeaflessIds(data, idAccessor, childrenAccessor)
        : new Set<string>(),
    [leavesOnly, cascade, data, idAccessor, childrenAccessor],
  )

  // Checking an internal node in `multi-leaf` would select nothing without cascading, or
  // without leaves below it.
  const hasCheckbox = useCallback(
    (node: NodeApi<NodeData>) =>
      !(leavesOnly && node.isInternal && (!cascade || leaflessIds.has(node.id))),
    [leavesOnly, cascade, leaflessIds],
  )

  // Python sends the nodes that the current selection checks, cascaded and in tree order,
  // with its indeterminate nodes.
  const argsChecked = useStableValue(args.checked)
  const argsIndeterminate = useStableValue(args.indeterminate)

  const [checked, setChecked] = useState(() => new Set(argsChecked))
  const [indeterminate, setIndeterminate] = useState(() => new Set(argsIndeterminate))

  // Also when `data` changes, which can change the cascaded nodes.
  const { currentRef, record } = useSyncedState(argsChecked, args.revision, (ids) => {
    setChecked(new Set(ids))
    setIndeterminate(new Set(argsIndeterminate))
  })

  // New `data` can move checked nodes to other parents without changing them, so also show
  // Python's indeterminate nodes when it sends the checked nodes shown.
  useEffect(() => {
    if (!arraysEqual(argsChecked, currentRef.current)) return

    setIndeterminate((shown) =>
      shown.size === argsIndeterminate.length &&
      argsIndeterminate.every((id) => shown.has(id))
        ? shown
        : new Set(argsIndeterminate),
    )
  }, [argsChecked, argsIndeterminate, currentRef])

  const treeRef = useRef<TreeApi<NodeData> | undefined>(undefined)
  const { height, handleToggle, rootStyle, setArea, areaStyle, isEmpty, emptyHeight } =
    useTreeHeight(args, treeRef)

  // Streamlit passes a new `setStateValue` whenever the arguments change, so read it from a
  // ref, or the rows would render again on every rerun.
  const setStateValueRef = useRef(setStateValue)
  useLayoutEffect(() => {
    setStateValueRef.current = setStateValue
  })

  const toggleNode = useCallback(
    (node: NodeApi<NodeData>) => {
      if (isNodeDisabled(node.id)) return

      const nextChecked = new Set(checked)
      const nextIndeterminate = new Set(indeterminate)

      // With disabled descendants, a parent stays indeterminate after checking it.
      const willCheck = cascade
        ? !enabledLeavesChecked(node, checked, unselectableIds, leaflessIds)
        : !checked.has(node.id)

      if (cascade) {
        cascadeDown(
          node,
          willCheck,
          nextChecked,
          nextIndeterminate,
          unselectableIds,
          leaflessIds,
        )
        cascadeUp(node, nextChecked, nextIndeterminate, leaflessIds)
      } else if (willCheck) {
        nextChecked.add(node.id)
      } else {
        nextChecked.delete(node.id)
      }

      // Python sends the current state, so only send changes from it to avoid reruns.
      const root = node.tree.root
      const checkedIds = inTreeOrder(nextChecked, root)
      if (arraysEqual(checkedIds, currentRef.current)) return

      setChecked(nextChecked)
      setIndeterminate(nextIndeterminate)
      record(checkedIds)

      // In `multi-leaf`, checked internal nodes are shown but not part of the value.
      setStateValueRef.current(
        "selection",
        inTreeOrder(nextChecked, root, (n) => !leavesOnly || n.isLeaf),
      )
    },
    [
      checked,
      indeterminate,
      cascade,
      leavesOnly,
      isNodeDisabled,
      unselectableIds,
      leaflessIds,
      currentRef,
      record,
    ],
  )

  const rowState = useMemo(
    () => ({ icons, isNodeDisabled, hasCheckbox, checked, indeterminate, toggleNode }),
    [icons, isNodeDisabled, hasCheckbox, checked, indeterminate, toggleNode],
  )

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key !== " ") return

    // Without a checkbox, let react-arborist open or close the node.
    const focused = treeRef.current?.focusedNode
    if (!focused || !hasCheckbox(focused)) return

    e.preventDefault()
    e.stopPropagation()
    toggleNode(focused)
  }

  return (
    <div style={rootStyle}>
      <WidgetLabel
        label={args.label}
        labelVisibility={labelVisibilityArgToEnum(args.label_visibility)}
        disabled={disabled}
      >
        {args.help && <WidgetLabelHelpIcon content={args.help} label={args.label} />}
      </WidgetLabel>
      {/* Capture Space before react-arborist, which would also open or close internal rows.
          Only on the tree: react-arborist keeps its focused node when the label's help icon
          takes the focus. */}
      <div ref={setArea} style={areaStyle} onKeyDownCapture={handleKeyDown}>
        <RowContext.Provider value={rowState}>
          <Tree
            {...treeProps}
            // The visible label is hidden from screen readers, like Streamlit's widget labels.
            aria-label={args.label}
            height={height}
            onToggle={handleToggle}
            ref={treeRef}
            data={data}
          >
            {NodeRow}
          </Tree>
        </RowContext.Provider>
        {isEmpty && <EmptyMessage height={emptyHeight} />}
      </div>
    </div>
  )
}

// The internal nodes without leaves below them, like empty ones.
function findLeaflessIds(
  data: NodeData[],
  idAccessor: string,
  childrenAccessor: string,
): Set<string> {
  const result = new Set<string>()

  const visit = (node: NodeData): boolean => {
    const children = node[childrenAccessor]
    if (!Array.isArray(children)) return true

    // Not `some()`, which would skip the children after the first one with leaves.
    const hasLeaves = children.map(visit).includes(true)
    if (!hasLeaves) result.add(node[idAccessor] as string)
    return hasLeaves
  }

  data.forEach(visit)
  return result
}

// react-arborist builds `children` for collapsed and filtered-out nodes too.
// Like react-checkbox-tree, disabled nodes keep their state.
function cascadeDown(
  node: NodeApi<NodeData>,
  willCheck: boolean,
  checked: Set<string>,
  indeterminate: Set<string>,
  unselectableIds: Set<string>,
  leaflessIds: Set<string>,
) {
  const children = node.children ?? []
  for (const child of children) {
    if (!unselectableIds.has(child.id) && !leaflessIds.has(child.id)) {
      cascadeDown(
        child,
        willCheck,
        checked,
        indeterminate,
        unselectableIds,
        leaflessIds,
      )
    }
  }

  // Internal nodes follow their children, which disabled ones may leave unchanged.
  if (children.length > 0) {
    updateFromChildren(node, checked, indeterminate, leaflessIds)
  } else if (willCheck) {
    checked.add(node.id)
    indeterminate.delete(node.id)
  } else {
    checked.delete(node.id)
    indeterminate.delete(node.id)
  }
}

function cascadeUp(
  node: NodeApi<NodeData>,
  checked: Set<string>,
  indeterminate: Set<string>,
  leaflessIds: Set<string>,
) {
  for (let parent = node.parent; parent && !parent.isRoot; parent = parent.parent) {
    updateFromChildren(parent, checked, indeterminate, leaflessIds)
  }
}

// Whether all the leaves that checking the node reaches are checked: the leaves under it, except
// those under disabled nodes. Empty internal nodes count as leaves, except in `multi-leaf`.
function enabledLeavesChecked(
  node: NodeApi<NodeData>,
  checked: Set<string>,
  unselectableIds: Set<string>,
  leaflessIds: Set<string>,
): boolean {
  const children = node.children ?? []
  if (children.length === 0) return checked.has(node.id)

  return children.every(
    (child) =>
      unselectableIds.has(child.id) ||
      leaflessIds.has(child.id) ||
      enabledLeavesChecked(child, checked, unselectableIds, leaflessIds),
  )
}

// Checked if all children are, indeterminate if some are, ignoring the children without leaves
// below them in `multi-leaf`.
function updateFromChildren(
  node: NodeApi<NodeData>,
  checked: Set<string>,
  indeterminate: Set<string>,
  leaflessIds: Set<string>,
) {
  const children = (node.children ?? []).filter((child) => !leaflessIds.has(child.id))
  const allChecked = children.every((child) => checked.has(child.id))
  const anyChecked = children.some(
    (child) => checked.has(child.id) || indeterminate.has(child.id),
  )

  checked.delete(node.id)
  indeterminate.delete(node.id)

  if (allChecked) {
    checked.add(node.id)
  } else if (anyChecked) {
    indeterminate.add(node.id)
  }
}

function NodeRow({ node, style, dragHandle }: NodeRendererProps<NodeData>) {
  const rowState = useContext(RowContext)
  const disabled = rowState.isNodeDisabled(node.id)
  const hasCheckbox = rowState.hasCheckbox(node)
  const isChecked = rowState.checked.has(node.id)
  const isIndeterminate = rowState.indeterminate.has(node.id)
  const onToggle = rowState.toggleNode
  const label = nodeLabel(node)

  // Clicks on the checkbox reach the row too, so react-arborist focuses the row on any click
  // and Space toggles it.
  const handleRowClick = (e: React.MouseEvent) => {
    // Without a checkbox, each click opens or closes the node, like in `tree_view`.
    if (!hasCheckbox) {
      node.toggle()
      return
    }

    // A double-click checks the node once, with its first click, and opens or closes it.
    if (e.detail !== 2) onToggle(node)
  }

  const handleRowDoubleClick = (e: React.MouseEvent) => {
    if (node.isInternal && hasCheckbox) {
      e.stopPropagation()
      node.toggle()
    }
  }

  return (
    <div
      className={clsx(styles.node, disabled && styles.disabledNode, node.state)}
      ref={dragHandle}
      style={style}
      onClick={handleRowClick}
      onDoubleClick={handleRowDoubleClick}
    >
      <Chevron node={node} />
      {hasCheckbox ? (
        <CheckboxCell
          nodeId={node.id}
          label={label}
          checked={isChecked}
          indeterminate={isIndeterminate}
          disabled={disabled}
        />
      ) : (
        // Keeps labels aligned with the rows that have a checkbox.
        <span className={styles.checkboxWrapper} aria-hidden="true" />
      )}
      {renderIcon(node, rowState.icons)}
      {/* A checkbox names its row for screen readers. */}
      <span className={styles.label} aria-hidden={hasCheckbox}>
        {label}
      </span>
    </div>
  )
}

function CheckboxCell({
  nodeId,
  label,
  checked,
  indeterminate,
  disabled,
}: {
  nodeId: string
  label: string
  checked: boolean
  indeterminate: boolean
  disabled: boolean
}) {
  // On every render, since a click clears the input's `indeterminate` even when the row doesn't
  // change it.
  const ref = useRef<HTMLInputElement>(null)
  useLayoutEffect(() => {
    if (ref.current) {
      ref.current.indeterminate = indeterminate
    }
  })

  return (
    <span className={styles.checkboxWrapper}>
      <input
        ref={ref}
        type="checkbox"
        className={styles.checkbox}
        data-node-id={nodeId}
        checked={checked}
        disabled={disabled}
        // The row's click toggles it.
        readOnly
        tabIndex={-1}
        // Like the label of a native checkbox
        aria-label={label}
      />
      {(checked || indeterminate) && (
        <svg
          className={styles.checkmark}
          viewBox={indeterminate ? "0 0 14 14" : "0 0 17 13"}
          aria-hidden="true"
        >
          {indeterminate ? (
            // `st.checkbox` has no indeterminate state, so like the header checkbox of
            // `st.dataframe`: a line across the middle two thirds of the 16px box, here in
            // the 14px inside its border.
            <line x1="1.67" y1="7" x2="12.33" y2="7" />
          ) : (
            // BaseWeb's check mark, like `st.checkbox`.
            <path d="M6.50002 12.6L0.400024 6.60002L2.60002 4.40002L6.50002 8.40002L13.9 0.900024L16.1 3.10002L6.50002 12.6Z" />
          )}
        </svg>
      )}
    </span>
  )
}

export default TreeCheckbox
