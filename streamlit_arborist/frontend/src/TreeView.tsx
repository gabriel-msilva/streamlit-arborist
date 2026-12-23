import clsx from "clsx"
import React, { useRef } from "react"
import { NodeApi, NodeRendererProps, Tree, TreeApi } from "react-arborist"

import { Icons, NodeData, ViewArgs } from "./args"
import {
  Chevron,
  ComponentProps,
  nodeLabel,
  renderIcon,
  sharedTreeProps,
  useStableValue,
} from "./shared"
import { useTreeHeight } from "./size"
import styles from "./arborist.module.css"

function TreeView({ args }: ComponentProps<ViewArgs>): React.ReactElement {
  const data = useStableValue(args.data)
  const icons = args.icons

  const treeRef = useRef<TreeApi<NodeData> | undefined>(undefined)
  const { height, handleToggle, rootStyle, setArea, areaStyle } = useTreeHeight(
    args,
    treeRef,
  )

  // react-arborist activates a node on click.
  const handleActivate = (node: NodeApi<NodeData>) => {
    if (node.isInternal) node.toggle()
  }

  const renderNode = (rendererProps: NodeRendererProps<NodeData>) => (
    <NodeRow rendererProps={rendererProps} icons={icons} />
  )

  return (
    <div style={rootStyle}>
      <div ref={setArea} style={areaStyle}>
        <Tree
          {...sharedTreeProps(args)}
          height={height}
          onToggle={handleToggle}
          ref={treeRef}
          data={data}
          disableSelect
          onActivate={handleActivate}
        >
          {renderNode}
        </Tree>
      </div>
    </div>
  )
}

interface NodeRowProps {
  rendererProps: NodeRendererProps<NodeData>
  icons: Icons
}

function NodeRow({ rendererProps, icons }: NodeRowProps) {
  const { node, style, dragHandle } = rendererProps

  return (
    <div
      // Only internal rows react to clicks, to open or close them.
      className={clsx(styles.node, node.isLeaf && styles.staticNode, node.state)}
      ref={dragHandle}
      style={style}
    >
      <Chevron node={node} />
      {renderIcon(node, icons)}
      <span className={styles.label}>{nodeLabel(node)}</span>
    </div>
  )
}

export default TreeView
