import clsx from "clsx"
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react"
import { NodeApi, NodeRendererProps, Tree, TreeApi } from "react-arborist"

import { CheckboxArgs, Icons, NodeData } from "./args"
import {
  arraysEqual,
  Chevron,
  ComponentProps,
  inTreeOrder,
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

// The checked state of the rows.
// A context, so the row renderer passed to react-arborist doesn't change when it does:
// react-arborist rebuilds its whole node index when any prop changes identity.
interface CheckState {
  checked: Set<string>
  indeterminate: Set<string>
  toggleNode: (node: NodeApi<NodeData>) => void
}

const CheckStateContext = createContext<CheckState>({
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

  const treeRef = useRef<TreeApi<NodeData> | undefined>(undefined)
  const { height, handleToggle, rootStyle, setArea, areaStyle } = useTreeHeight(
    args,
    treeRef,
  )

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
      const willCheck = !checked.has(node.id)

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

  const checkState = useMemo(
    () => ({ checked, indeterminate, toggleNode }),
    [checked, indeterminate, toggleNode],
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

  // react-arborist renders rows with it as a component, so a new function would remount them.
  const renderNode = useCallback(
    (rendererProps: NodeRendererProps<NodeData>) => (
      <NodeRow
        rendererProps={rendererProps}
        icons={icons}
        disabled={isNodeDisabled(rendererProps.node.id)}
        hasCheckbox={hasCheckbox(rendererProps.node)}
      />
    ),
    [icons, isNodeDisabled, hasCheckbox],
  )

  return (
    // Capture Space before react-arborist, which would also open or close internal rows.
    <div style={rootStyle} onKeyDownCapture={handleKeyDown}>
      <WidgetLabel
        label={args.label}
        labelVisibility={labelVisibilityArgToEnum(args.label_visibility)}
        disabled={disabled}
      >
        {args.help && <WidgetLabelHelpIcon content={args.help} label={args.label} />}
      </WidgetLabel>
      <div ref={setArea} style={areaStyle}>
        <CheckStateContext.Provider value={checkState}>
          <Tree
            {...treeProps}
            // The visible label is hidden from screen readers, like Streamlit's widget labels.
            aria-label={args.label}
            height={height}
            onToggle={handleToggle}
            ref={treeRef}
            data={data}
          >
            {renderNode}
          </Tree>
        </CheckStateContext.Provider>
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
  const enabledChildren = (node.children ?? []).filter(
    (child) => !unselectableIds.has(child.id),
  )
  for (const child of enabledChildren) {
    cascadeDown(child, willCheck, checked, indeterminate, unselectableIds)
  }

  // With disabled children, the node follows them instead.
  if (enabledChildren.length < (node.children?.length ?? 0)) {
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

interface NodeRowProps {
  rendererProps: NodeRendererProps<NodeData>
  icons: Icons
  disabled: boolean
  hasCheckbox: boolean
}

function NodeRow({ rendererProps, icons, hasCheckbox, disabled }: NodeRowProps) {
  const { node, style, dragHandle } = rendererProps
  const { checked, indeterminate, toggleNode: onToggle } = useContext(CheckStateContext)
  const isChecked = checked.has(node.id)
  const isIndeterminate = indeterminate.has(node.id)

  const handleRowClick = (e: React.MouseEvent) => {
    // Click toggles the check (cascade for internals). We DON'T stop propagation here:
    // let `react-arborist` handle row focus so Space can target it from the keyboard handler.
    // The chevron and checkbox each have their own handlers with `stopPropagation()` to
    // avoid double-firing.
    //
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
          checked={isChecked}
          indeterminate={isIndeterminate}
          disabled={disabled}
          onToggle={() => onToggle(node)}
        />
      ) : (
        // Keeps labels aligned with the rows that have a checkbox.
        <span className={styles.checkboxWrapper} aria-hidden="true" />
      )}
      {renderIcon(node, icons)}
      {nodeLabel(node)}
    </div>
  )
}

function CheckboxCell({
  nodeId,
  checked,
  indeterminate,
  disabled,
  onToggle,
}: {
  nodeId: string
  checked: boolean
  indeterminate: boolean
  disabled: boolean
  onToggle: () => void
}) {
  const ref = useRef<HTMLInputElement>(null)
  useEffect(() => {
    if (ref.current) {
      ref.current.indeterminate = indeterminate
    }
  }, [indeterminate, checked])

  return (
    <span className={styles.checkboxWrapper}>
      <input
        ref={ref}
        type="checkbox"
        className={styles.checkbox}
        data-node-id={nodeId}
        checked={checked}
        disabled={disabled}
        onChange={onToggle}
        onClick={(e) => e.stopPropagation()}
        tabIndex={-1}
        aria-label={`Toggle ${nodeId}`}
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
