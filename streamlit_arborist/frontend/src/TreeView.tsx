import clsx from "clsx"
import React, { createContext, useCallback, useContext, useRef } from "react"
import { NodeApi, NodeRendererProps, Tree, TreeApi } from "react-arborist"

import { Icons, NodeData, ViewArgs } from "./args"
import {
  Chevron,
  EmptyMessage,
  ComponentProps,
  NO_ICONS,
  nodeLabel,
  renderIcon,
  useSharedTreeProps,
  useStableValue,
} from "./shared"
import { useTreeHeight } from "./size"
import styles from "./arborist.module.css"

// The icons of the rows.
// A context, so react-arborist gets the same row component on every render: it renders rows
// with it as a component type, and rebuilds its whole node index when any prop changes.
const IconsContext = createContext<Icons>(NO_ICONS)

function TreeView({ args }: ComponentProps<ViewArgs>): React.ReactElement {
  const data = useStableValue(args.data)
  const icons = useStableValue(args.icons)
  const treeProps = useSharedTreeProps(args)

  const treeRef = useRef<TreeApi<NodeData> | undefined>(undefined)
  const { height, handleToggle, rootStyle, setArea, areaStyle, isEmpty, emptyHeight } =
    useTreeHeight(args, treeRef)

  // react-arborist activates a node on click.
  const handleActivate = useCallback((node: NodeApi<NodeData>) => {
    if (node.isInternal) node.toggle()
  }, [])

  return (
    <div style={rootStyle}>
      <div ref={setArea} style={areaStyle}>
        <IconsContext.Provider value={icons}>
          <Tree
            {...treeProps}
            height={height}
            onToggle={handleToggle}
            ref={treeRef}
            data={data}
            disableSelect
            onActivate={handleActivate}
          >
            {NodeRow}
          </Tree>
        </IconsContext.Provider>
        {isEmpty && <EmptyMessage height={emptyHeight} />}
      </div>
    </div>
  )
}

function NodeRow({ node, style, dragHandle }: NodeRendererProps<NodeData>) {
  const icons = useContext(IconsContext)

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
