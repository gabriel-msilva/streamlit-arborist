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

  // Without cascading, checking an internal node in `multi-leaf` would select nothing.
  const hasCheckbox = useCallback(
    (node: NodeApi<NodeData>) => !(leavesOnly && !cascade && node.isInternal),
    [leavesOnly, cascade],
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

  // Python sends the current state, so only send changes from it to avoid reruns.
  useEffect(() => {
    const root = treeRef.current?.root
    if (!root) return

    const checkedIds = inTreeOrder(checked, root)
    if (arraysEqual(checkedIds, currentRef.current)) return

    record(checkedIds)

    // In `multi-leaf`, checked internal nodes are shown but not part of the value.
    setStateValue(
      "selection",
      inTreeOrder(checked, root, (node) => !leavesOnly || node.isLeaf),
    )
  }, [checked, leavesOnly, setStateValue, currentRef, record])

  const toggleNode = useCallback(
    (node: NodeApi<NodeData>) => {
      if (isNodeDisabled(node.id)) return

      const nextChecked = new Set(checked)
      const nextIndeterminate = new Set(indeterminate)

      // With disabled descendants, a parent stays indeterminate after checking it.
      const willCheck = cascade
        ? !enabledLeavesChecked(node, checked, unselectableIds)
        : !checked.has(node.id)

      if (cascade) {
        cascadeDown(node, willCheck, nextChecked, nextIndeterminate, unselectableIds)
        cascadeUp(node, nextChecked, nextIndeterminate)
      } else if (willCheck) {
        nextChecked.add(node.id)
      } else {
        nextChecked.delete(node.id)
      }

      setChecked(nextChecked)
      setIndeterminate(nextIndeterminate)
    },
    [checked, indeterminate, cascade, isNodeDisabled, unselectableIds],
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

// react-arborist builds `children` for collapsed and filtered-out nodes too.
// Like react-checkbox-tree, disabled nodes keep their state.
function cascadeDown(
  node: NodeApi<NodeData>,
  willCheck: boolean,
  checked: Set<string>,
  indeterminate: Set<string>,
  unselectableIds: Set<string>,
) {
  const children = node.children ?? []
  for (const child of children) {
    if (!unselectableIds.has(child.id)) {
      cascadeDown(child, willCheck, checked, indeterminate, unselectableIds)
    }
  }

  // Internal nodes follow their children, which disabled ones may leave unchanged.
  if (children.length > 0) {
    updateFromChildren(node, checked, indeterminate)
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
) {
  for (let parent = node.parent; parent && !parent.isRoot; parent = parent.parent) {
    updateFromChildren(parent, checked, indeterminate)
  }
}

// Whether all the leaves that checking the node reaches are checked: the leaves under it, except
// those under disabled nodes. Empty internal nodes count as leaves.
function enabledLeavesChecked(
  node: NodeApi<NodeData>,
  checked: Set<string>,
  unselectableIds: Set<string>,
): boolean {
  const children = node.children ?? []
  if (children.length === 0) return checked.has(node.id)

  return children.every(
    (child) =>
      unselectableIds.has(child.id) ||
      enabledLeavesChecked(child, checked, unselectableIds),
  )
}

// Checked if all children are, indeterminate if some are.
function updateFromChildren(
  node: NodeApi<NodeData>,
  checked: Set<string>,
  indeterminate: Set<string>,
) {
  const children = node.children ?? []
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
    // `e.detail` is the click count for this gesture:
    //   1 = single,
    //   2 = the 2nd click of a double-click.
    // Skipping `detail === 2` means the toggle from click 1 stands and the
    // double-click handler can add open/close on top of it.
    // (net effect: double-click toggles check AND open/close)
    if (e.detail === 2) return

    // Without a checkbox, clicking the row opens or closes the node.
    if (hasCheckbox) {
      onToggle(node)
    } else {
      node.toggle()
    }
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
