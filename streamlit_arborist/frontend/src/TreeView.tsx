import clsx from "clsx"
import React, { useCallback, useRef } from "react"
import { NodeApi, NodeRendererProps, Tree, TreeApi } from "react-arborist"

import { Icons, NodeData, ViewArgs } from "./args"
import {
  Chevron,
  ComponentProps,
  nodeLabel,
  renderIcon,
  useSharedTreeProps,
  useStableValue,
} from "./shared"
import { useTreeHeight } from "./size"
import styles from "./arborist.module.css"

function TreeView({ args }: ComponentProps<ViewArgs>): React.ReactElement {
  const data = useStableValue(args.data)
  const icons = useStableValue(args.icons)
  const treeProps = useSharedTreeProps(args)

  const treeRef = useRef<TreeApi<NodeData> | undefined>(undefined)
  const { height, handleToggle, rootStyle, setArea, areaStyle } = useTreeHeight(
    args,
    treeRef,
  )

  // react-arborist activates a node on click.
  const handleActivate = useCallback((node: NodeApi<NodeData>) => {
    if (node.isInternal) node.toggle()
  }, [])

  // react-arborist renders rows with it as a component, so a new function would remount them.
  const renderNode = useCallback(
    (rendererProps: NodeRendererProps<NodeData>) => (
      <NodeRow rendererProps={rendererProps} icons={icons} />
    ),
    [icons],
  )

  return (
    <div style={rootStyle}>
      <div ref={setArea} style={areaStyle}>
        <Tree
          {...treeProps}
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
