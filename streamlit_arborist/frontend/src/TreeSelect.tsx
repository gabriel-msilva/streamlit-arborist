import clsx from "clsx"
import React, { useRef, useState } from "react"
import { NodeApi, NodeRendererProps, Tree } from "react-arborist"

import {
  Chevron,
  ComponentProps,
  Icons,
  renderIcon,
  sharedTreeProps,
  useStableValue,
} from "./shared"
import styles from "./arborist.module.css"

function TreeSelect({ args, setStateValue }: ComponentProps): React.ReactElement {
  const data = useStableValue(args["data"])
  const icons = args["icons"] as Icons
  const selectInternalNodes = (args["selection_mode"] as string).endsWith("-node")

  // Like react-arborist, nodes with a children list are internal, even an empty one.
  const isInternal = (nodeData: any) =>
    Array.isArray(nodeData[args["children_accessor"]])

  // react-arborist activates a node on click, after selecting it if it's selectable.
  const handleActivate = (node: NodeApi<any>) => {
    if (node.isInternal && !selectInternalNodes) node.toggle()
  }

  // Like Streamlit widgets, `default` only sets the starting selection.
  const [initialSelection] = useState<string | undefined>(args["default"] ?? undefined)

  // Python starts from `default`, so only send changes from it to avoid reruns.
  const selectedRef = useRef<string | null>(initialSelection ?? null)
  const handleSelect = (nodes: NodeApi<any>[]) => {
    // An empty list means nothing is selected.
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
      {...sharedTreeProps(args)}
      data={data}
      disableSelect={selectInternalNodes ? false : isInternal}
      selection={initialSelection}
      onSelect={handleSelect}
      onActivate={handleActivate}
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

  // A click selects selectable internal nodes, so a double-click also opens or closes them.
  const handleDoubleClick = () => {
    if (node.isInternal && selectInternalNodes) node.toggle()
  }

  return (
    <div
      className={clsx(styles.node, styles.selectNode, node.state)}
      ref={dragHandle}
      style={style}
      onDoubleClick={handleDoubleClick}
    >
      <Chevron node={node} />
      {renderIcon(node, icons)}
      <span className={styles.label}>{node.data.name || node.id}</span>
    </div>
  )
}

export default TreeSelect
