import clsx from "clsx"
import React, { useEffect, useRef, useState } from "react"
import { NodeApi, NodeRendererProps, Tree, TreeApi } from "react-arborist"

import { ComponentProps, Icons, renderIcon, useStableValue } from "./shared"
import styles from "./arborist.module.css"

function TreeCheckbox({ args, setStateValue }: ComponentProps): React.ReactElement {
  const data = useStableValue(args["data"])
  const icons = args["icons"] as Icons

  // Python sends `checked` cascaded and in tree order, with its indeterminate nodes.
  const seed = useStableValue(args["checked"] as string[])
  const seedIndeterminate = useStableValue(args["indeterminate"] as string[])

  const [checked, setChecked] = useState(() => new Set(seed))
  const [indeterminate, setIndeterminate] = useState(() => new Set(seedIndeterminate))

  // Reset to `checked` when `data` changes, but not when only `checked` changes,
  // so reruns don't overwrite the user's checks.
  const [prevData, setPrevData] = useState(data)
  if (data !== prevData) {
    setPrevData(data)
    setChecked(new Set(seed))
    setIndeterminate(new Set(seedIndeterminate))
  }

  const treeRef = useRef<TreeApi<any> | undefined>(undefined)

  // Python starts from `checked`, so only send changes from it to avoid reruns.
  const sentRef = useRef<string[]>(seed)
  useEffect(() => {
    const root = treeRef.current?.root
    if (!root) return

    const value = inTreeOrder(checked, root)
    if (!arraysEqual(value, sentRef.current)) {
      sentRef.current = value
      setStateValue("checked", value)
    }
  }, [checked, setStateValue])

  const toggleNode = (node: NodeApi<any>) => {
    const nextChecked = new Set(checked)
    const nextIndeterminate = new Set(indeterminate)

    cascadeDown(node, !checked.has(node.id), nextChecked, nextIndeterminate)
    cascadeUp(node, nextChecked, nextIndeterminate)

    setChecked(nextChecked)
    setIndeterminate(nextIndeterminate)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key !== " ") return

    const focused = treeRef.current?.focusedNode
    if (!focused) return

    e.preventDefault()
    e.stopPropagation()
    toggleNode(focused)
  }

  const renderNode = (rendererProps: NodeRendererProps<any>) => (
    <NodeRow
      rendererProps={rendererProps}
      icons={icons}
      isChecked={checked.has(rendererProps.node.id)}
      isIndeterminate={indeterminate.has(rendererProps.node.id)}
      onToggle={toggleNode}
    />
  )

  return (
    // Capture Space before react-arborist, which would also open or close internal rows.
    <div onKeyDownCapture={handleKeyDown}>
      <Tree
        ref={treeRef}
        data={data}
        // Sizes
        rowHeight={args["row_height"]}
        overscanCount={args["overscan_count"]}
        width={args["width"]}
        height={args["height"]}
        indent={args["indent"]}
        paddingTop={args["padding_top"]}
        paddingBottom={args["padding_bottom"]}
        padding={args["padding"]}
        // Config
        childrenAccessor={args["children_accessor"]}
        idAccessor={args["id_accessor"]}
        openByDefault={args["open_by_default"]}
        disableMultiSelection={true}
        disableEdit={true}
        disableDrag={true}
        disableDrop={true}
        // Open State
        initialOpenState={args["initial_open_state"]}
        // Search
        searchTerm={args["search_term"]}
      >
        {renderNode}
      </Tree>
    </div>
  )
}

// react-arborist builds `children` for collapsed and filtered-out nodes too.
function cascadeDown(
  node: NodeApi<any>,
  willCheck: boolean,
  checked: Set<string>,
  indeterminate: Set<string>,
) {
  if (willCheck) {
    checked.add(node.id)
  } else {
    checked.delete(node.id)
  }

  indeterminate.delete(node.id)

  for (const child of node.children ?? []) {
    cascadeDown(child, willCheck, checked, indeterminate)
  }
}

function cascadeUp(
  node: NodeApi<any>,
  checked: Set<string>,
  indeterminate: Set<string>,
) {
  for (let parent = node.parent; parent && !parent.isRoot; parent = parent.parent) {
    const children = parent.children ?? []
    const allChecked = children.every((child) => checked.has(child.id))
    const anyChecked = children.some(
      (child) => checked.has(child.id) || indeterminate.has(child.id),
    )

    checked.delete(parent.id)
    indeterminate.delete(parent.id)

    if (allChecked) {
      checked.add(parent.id)
    } else if (anyChecked) {
      indeterminate.add(parent.id)
    }
  }
}

function inTreeOrder(ids: Set<string>, root: NodeApi<any>): string[] {
  const result: string[] = []
  const visit = (node: NodeApi<any>) => {
    if (ids.has(node.id)) result.push(node.id)
    node.children?.forEach(visit)
  }

  root.children?.forEach(visit)

  return result
}

function arraysEqual(a: string[], b: string[]): boolean {
  return a.length === b.length && a.every((value, i) => value === b[i])
}

interface NodeRowProps {
  rendererProps: NodeRendererProps<any>
  icons: Icons
  isChecked: boolean
  isIndeterminate: boolean
  onToggle: (node: NodeApi<any>) => void
}

function NodeRow({
  rendererProps,
  icons,
  isChecked,
  isIndeterminate,
  onToggle,
}: NodeRowProps) {
  const { node, style, dragHandle } = rendererProps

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
    onToggle(node)
  }

  const handleRowDoubleClick = (e: React.MouseEvent) => {
    if (node.isInternal) {
      e.stopPropagation()
      node.toggle()
    }
  }

  const chevronElement = node.isInternal ? (
    <span
      className={styles.chevron}
      onClick={(e) => {
        e.stopPropagation()
        node.toggle()
      }}
      role="button"
      aria-label={node.isOpen ? "Collapse" : "Expand"}
    >
      <span className="material-symbols-rounded">chevron_forward</span>
    </span>
  ) : (
    <span className={styles.chevronSpacer} aria-hidden="true" />
  )

  return (
    <div
      className={clsx(styles.node, node.state)}
      ref={dragHandle}
      style={style}
      onClick={handleRowClick}
      onDoubleClick={handleRowDoubleClick}
    >
      {chevronElement}
      <CheckboxCell
        nodeId={node.id}
        checked={isChecked}
        indeterminate={isIndeterminate}
        onToggle={() => onToggle(node)}
      />
      {renderIcon(node, icons)}
      {node.data.name || node.id}
    </div>
  )
}

function CheckboxCell({
  nodeId,
  checked,
  indeterminate,
  onToggle,
}: {
  nodeId: string
  checked: boolean
  indeterminate: boolean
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
        onChange={onToggle}
        onClick={(e) => e.stopPropagation()}
        tabIndex={-1}
        aria-label={`Toggle ${nodeId}`}
      />
      {(checked || indeterminate) && (
        <svg className={styles.checkmark} viewBox="0 0 10 8" aria-hidden="true">
          {indeterminate ? (
            <line x1="1" y1="4" x2="9" y2="4" />
          ) : (
            <polyline points="1 4 4 7 9 1" />
          )}
        </svg>
      )}
    </span>
  )
}

export default TreeCheckbox
