import clsx from "clsx"
import React, { useRef } from "react"
import { NodeApi, NodeRendererProps, Tree } from "react-arborist"

import { ComponentProps, Icons, renderIcon, useStableValue } from "./shared"
import styles from "./arborist.module.css"

function TreeView({ args, setStateValue }: ComponentProps): React.ReactElement {
  const data = useStableValue(args["data"])
  const icons = args["icons"] as Icons
  const selectInternalNodes = args["select_internal_nodes"] as boolean

  // Like react-arborist, nodes with a children list are internal, even an empty one.
  const isInternal = (nodeData: any) =>
    Array.isArray(nodeData[args["children_accessor"]])

  // react-arborist activates a node on click, after selecting it if it's selectable.
  const handleActivate = (node: NodeApi<any>) => {
    if (node.isInternal && !selectInternalNodes) node.toggle()
  }

  // Python starts from `selection`, so only send changes from it to avoid reruns.
  const selectedRef = useRef<string | null>(args["selection"] ?? null)
  const handleSelect = (nodes: NodeApi<any>[]) => {
    // An empty list means deselected, e.g. after `selection` changed to `None`.
    const selected = nodes[0]?.id ?? null

    if (selected !== selectedRef.current) {
      selectedRef.current = selected
      setStateValue("selected", selected)
    }
  }

  const renderNode = (rendererProps: NodeRendererProps<any>) => (
    <NodeRow
      rendererProps={rendererProps}
      icons={icons}
      selectInternalNodes={selectInternalNodes}
    />
  )

  return (
    <Tree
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
      disableSelect={selectInternalNodes ? false : isInternal}
      disableEdit={true}
      disableDrag={true}
      disableDrop={true}
      // Event handlers
      onSelect={handleSelect}
      onActivate={handleActivate}
      // Selection
      selection={args["selection"]}
      // Open State
      initialOpenState={args["initial_open_state"]}
      // Search
      searchTerm={args["search_term"]}
    >
      {renderNode}
    </Tree>
  )
}

interface NodeRowProps {
  rendererProps: NodeRendererProps<any>
  icons: Icons
  selectInternalNodes: boolean
}

function NodeRow({ rendererProps, icons, selectInternalNodes }: NodeRowProps) {
  const { node, style, dragHandle } = rendererProps

  const handleIconClick = (e: React.MouseEvent) => {
    if (node.isInternal) {
      e.stopPropagation()
      node.toggle()
    }
  }

  const iconElement =
    node.isInternal && selectInternalNodes ? (
      <span
        className={styles.iconClickTarget}
        onClick={handleIconClick}
        role="button"
        aria-label={node.isOpen ? "Collapse" : "Expand"}
      >
        {renderIcon(node, icons)}
      </span>
    ) : (
      renderIcon(node, icons)
    )

  const labelElement =
    node.isInternal && selectInternalNodes ? (
      <span
        className={styles.label}
        onDoubleClick={(e) => {
          e.stopPropagation()
          node.toggle()
        }}
      >
        {node.data.name || node.id}
      </span>
    ) : (
      node.data.name || node.id
    )

  return (
    <div
      className={clsx(styles.node, styles.viewNode, node.state)}
      ref={dragHandle}
      style={style}
    >
      {iconElement}
      {labelElement}
    </div>
  )
}

export default TreeView
