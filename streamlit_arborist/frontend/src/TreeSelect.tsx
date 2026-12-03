import clsx from "clsx"
import React, { useEffect, useRef, useState } from "react"
import { NodeApi, NodeRendererProps, Tree, TreeApi } from "react-arborist"

import {
  arraysEqual,
  Chevron,
  ComponentProps,
  Icons,
  inTreeOrder,
  renderIcon,
  sharedTreeProps,
  useStableValue,
} from "./shared"
import {
  labelVisibilityArgToEnum,
  WidgetLabel,
  WidgetLabelHelpIcon,
} from "./WidgetLabel"
import styles from "./arborist.module.css"

function TreeSelect({ args, setStateValue }: ComponentProps): React.ReactElement {
  const data = useStableValue(args["data"])
  const icons = args["icons"] as Icons
  const selectionMode = args["selection_mode"] as string
  const isMulti = selectionMode.startsWith("multi-")
  const selectInternalNodes = selectionMode.endsWith("-node")

  // Like Streamlit's disabled widgets, the value can't change, but nodes still open and close.
  const disabled = args["disabled"] as boolean

  // Like react-arborist, nodes with a children list are internal, even an empty one.
  const isInternal = (nodeData: any) =>
    Array.isArray(nodeData[args["children_accessor"]])

  // react-arborist activates a node on click, after selecting it if it's selectable.
  const handleActivate = (node: NodeApi<any>) => {
    if (node.isInternal && !selectInternalNodes) node.toggle()
  }

  const treeRef = useRef<TreeApi<any> | undefined>(undefined)

  // Like Streamlit widgets, `default` only sets the starting selection.
  // Python sends it in tree order.
  const [initialSelection] = useState<string[]>(() => args["default"] ?? [])

  // Python starts from `default`, so only send changes from it to avoid reruns.
  const sentRef = useRef<string[]>(initialSelection)

  // react-arborist sets its own selection while it mounts, before `default` is applied.
  const readyRef = useRef(false)

  const handleSelect = (nodes: NodeApi<any>[]) => {
    const root = treeRef.current?.root
    if (!readyRef.current || !root) return

    const value = inTreeOrder(new Set(nodes.map((node) => node.id)), root)
    if (!arraysEqual(value, sentRef.current)) {
      sentRef.current = value
      setStateValue("selection", value)
    }
  }

  useEffect(() => {
    readyRef.current = true

    const tree = treeRef.current
    const last = initialSelection.at(-1)
    if (tree && last !== undefined) {
      tree.setSelection({ ids: initialSelection, anchor: last, mostRecent: last })
      tree.scrollTo(initialSelection[0])
    }

    // When remounted, like StrictMode does in development, react-arborist sets its own
    // selection again before this effect applies `default` again.
    return () => {
      readyRef.current = false
    }
  }, [initialSelection])

  const renderNode = (rendererProps: NodeRendererProps<any>) => (
    <NodeRow
      rendererProps={rendererProps}
      icons={icons}
      selectInternalNodes={selectInternalNodes}
    />
  )

  return (
    <div className={clsx(disabled && styles.disabled)}>
      <WidgetLabel
        label={args["label"]}
        labelVisibility={labelVisibilityArgToEnum(args["label_visibility"])}
        disabled={disabled}
      >
        {args["help"] && (
          <WidgetLabelHelpIcon content={args["help"]} label={args["label"]} />
        )}
      </WidgetLabel>
      <Tree
        {...sharedTreeProps(args)}
        ref={treeRef}
        data={data}
        disableMultiSelection={!isMulti}
        disableSelect={disabled || (selectInternalNodes ? false : isInternal)}
        onSelect={handleSelect}
        onActivate={handleActivate}
      >
        {renderNode}
      </Tree>
    </div>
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
