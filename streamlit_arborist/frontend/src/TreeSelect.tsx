import clsx from "clsx"
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react"
import { NodeApi, NodeRendererProps, Tree, TreeApi } from "react-arborist"

import { Icons, NodeData, SelectArgs } from "./args"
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

function TreeSelect({
  args,
  setStateValue,
}: ComponentProps<SelectArgs>): React.ReactElement {
  const data = useStableValue(args.data)
  const icons = useStableValue(args.icons)
  const treeProps = useSharedTreeProps(args)
  const selectionMode = args.selection_mode
  const isMulti = selectionMode.startsWith("multi-")
  const selectInternalNodes = selectionMode.endsWith("-node")

  // Like Streamlit's disabled widgets, the value can't change, but nodes still open and close.
  const disabled = args.disabled

  // Python finds the nodes that `disable_select` disables.
  // react-arborist rebuilds its whole node index when any prop changes identity, so the
  // functions passed to it only change with their values.
  const disableSelect = useStableValue(args.disable_select)
  const unselectableIds = useMemo(() => new Set(disableSelect), [disableSelect])
  const isNodeDisabled = useCallback(
    (id: string) => disabled || unselectableIds.has(id),
    [disabled, unselectableIds],
  )

  // Like react-arborist, nodes with a children list are internal, even an empty one.
  const idAccessor = args.id_accessor
  const childrenAccessor = args.children_accessor
  const isUnselectable = useCallback(
    (nodeData: NodeData) =>
      isNodeDisabled(nodeData[idAccessor] as string) ||
      (!selectInternalNodes && Array.isArray(nodeData[childrenAccessor])),
    [isNodeDisabled, idAccessor, childrenAccessor, selectInternalNodes],
  )

  // react-arborist activates a node on click, after selecting it if it's selectable.
  const handleActivate = useCallback(
    (node: NodeApi<NodeData>) => {
      if (node.isInternal && !selectInternalNodes) node.toggle()
    },
    [selectInternalNodes],
  )

  const treeRef = useRef<TreeApi<NodeData> | undefined>(undefined)
  const { height, handleToggle, rootStyle, setArea, areaStyle } = useTreeHeight(
    args,
    treeRef,
  )

  const setSelection = useCallback((ids: string[]) => {
    const last = ids.at(-1) ?? null
    treeRef.current?.setSelection({ ids, anchor: last, mostRecent: last })
  }, [])

  // Python sends the current selection in tree order, so only send changes from it to avoid
  // reruns.
  const selection = useStableValue(args.selection)
  const { currentRef, record } = useSyncedState(selection, args.revision, setSelection)
  const [initialSelection] = useState(() => selection)

  // react-arborist sets its own selection while it mounts, before the selection is applied.
  const readyRef = useRef(false)

  const handleSelect = useCallback(
    (nodes: NodeApi<NodeData>[]) => {
      const tree = treeRef.current
      if (!readyRef.current || !tree) return

      const value = inTreeOrder(new Set(nodes.map((node) => node.id)), tree.root)
      if (arraysEqual(value, currentRef.current)) return

      // Some react-arborist actions don't check `disableSelect`, like a click below the
      // rows, which deselects all nodes, so put the selection back.
      if (disabled) {
        setSelection(currentRef.current)
        return
      }

      record(value)
      setStateValue("selection", value)
    },
    [disabled, currentRef, record, setSelection, setStateValue],
  )

  useEffect(() => {
    readyRef.current = true

    const tree = treeRef.current
    const last = initialSelection.at(-1)
    if (tree && last !== undefined) {
      tree.setSelection({ ids: initialSelection, anchor: last, mostRecent: last })
      tree.scrollTo(initialSelection[0])
    }

    // When remounted, like StrictMode does in development, react-arborist sets its own
    // selection again before this effect applies the selection again.
    return () => {
      readyRef.current = false
    }
  }, [initialSelection])

  // react-arborist renders rows with it as a component, so a new function would remount them.
  const renderNode = useCallback(
    (rendererProps: NodeRendererProps<NodeData>) => (
      <NodeRow
        rendererProps={rendererProps}
        icons={icons}
        selectInternalNodes={selectInternalNodes}
        isDisabled={isNodeDisabled(rendererProps.node.id)}
      />
    ),
    [icons, selectInternalNodes, isNodeDisabled],
  )

  return (
    <div style={rootStyle}>
      <WidgetLabel
        label={args.label}
        labelVisibility={labelVisibilityArgToEnum(args.label_visibility)}
        disabled={disabled}
      >
        {args.help && <WidgetLabelHelpIcon content={args.help} label={args.label} />}
      </WidgetLabel>
      <div ref={setArea} style={areaStyle}>
        <Tree
          {...treeProps}
          // The visible label is hidden from screen readers, like Streamlit's widget labels.
          aria-label={args.label}
          height={height}
          onToggle={handleToggle}
          ref={treeRef}
          data={data}
          disableMultiSelection={!isMulti}
          disableSelect={isUnselectable}
          onSelect={handleSelect}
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
  selectInternalNodes: boolean
  isDisabled: boolean
}

function NodeRow({
  rendererProps,
  icons,
  selectInternalNodes,
  isDisabled,
}: NodeRowProps) {
  const { node, style, dragHandle } = rendererProps

  // react-arborist deselects a node on Ctrl/Cmd-click without checking `disableSelect`,
  // e.g. a selected node that `data` disabled on a rerun.
  const handleClick = (e: React.MouseEvent) => {
    if ((e.ctrlKey || e.metaKey) && !node.isSelectable) e.stopPropagation()
  }

  // A click selects selectable internal nodes, so a double-click also opens or closes them.
  const handleDoubleClick = () => {
    if (node.isInternal && selectInternalNodes) node.toggle()
  }

  return (
    <div
      className={clsx(
        styles.node,
        styles.selectNode,
        isDisabled && styles.disabledNode,
        node.state,
      )}
      ref={dragHandle}
      style={style}
      onClick={handleClick}
      onDoubleClick={handleDoubleClick}
    >
      <Chevron node={node} />
      {renderIcon(node, icons)}
      <span className={styles.label}>{nodeLabel(node)}</span>
    </div>
  )
}

export default TreeSelect
