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

import { Icons, NodeData, SelectArgs } from "./args"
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

// What the rows need from the arguments.
// A context, so react-arborist gets the same row component on every render: it renders rows
// with it as a component type, and rebuilds its whole node index when any prop changes.
interface RowSettings {
  icons: Icons
  selectInternalNodes: boolean
  isNodeDisabled: (id: string) => boolean
}

const RowContext = createContext<RowSettings>({
  icons: NO_ICONS,
  selectInternalNodes: false,
  isNodeDisabled: () => false,
})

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
  const disableSelect = useStableValue(args.disable_select)
  const unselectableIds = useMemo(() => new Set(disableSelect), [disableSelect])
  const isNodeDisabled = useCallback(
    (id: string) => disabled || unselectableIds.has(id),
    [disabled, unselectableIds],
  )

  // react-arborist rebuilds its whole node index when any prop changes identity, but only reads
  // `disableSelect` and calls `onSelect` when the selection changes.
  // So they read what changes on a rerun from a ref, and keep their identity.
  // Streamlit also passes a new `setStateValue` whenever the arguments change.
  const latestRef = useRef({ disabled, isNodeDisabled, setStateValue })
  useLayoutEffect(() => {
    latestRef.current = { disabled, isNodeDisabled, setStateValue }
  })

  // Like react-arborist, nodes with a children list are internal, even an empty one.
  const idAccessor = args.id_accessor
  const childrenAccessor = args.children_accessor
  const isUnselectable = useCallback(
    (nodeData: NodeData) =>
      latestRef.current.isNodeDisabled(nodeData[idAccessor] as string) ||
      (!selectInternalNodes && Array.isArray(nodeData[childrenAccessor])),
    [idAccessor, childrenAccessor, selectInternalNodes],
  )

  // react-arborist activates a node on click, after selecting it if it's selectable.
  const handleActivate = useCallback(
    (node: NodeApi<NodeData>) => {
      if (node.isInternal && !selectInternalNodes) node.toggle()
    },
    [selectInternalNodes],
  )

  const treeRef = useRef<TreeApi<NodeData> | undefined>(undefined)
  const { height, handleToggle, rootStyle, setArea, areaStyle, isEmpty, emptyHeight } =
    useTreeHeight(args, treeRef)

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

  // react-arborist passes only the selected nodes that are visible, so read all the selected
  // IDs, including those in closed nodes or hidden by the search.
  const handleSelect = useCallback(() => {
    const tree = treeRef.current
    if (!readyRef.current || !tree) return

    const value = inTreeOrder(tree.selectedIds, tree.root)
    if (arraysEqual(value, currentRef.current)) return

    // Some react-arborist actions don't check `disableSelect`, like a click below the
    // rows, which deselects all nodes, so put the selection back.
    if (latestRef.current.disabled) {
      setSelection(currentRef.current)
      return
    }

    record(value)
    latestRef.current.setStateValue("selection", value)
  }, [currentRef, record, setSelection])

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

  const rowSettings = useMemo(
    () => ({ icons, selectInternalNodes, isNodeDisabled }),
    [icons, selectInternalNodes, isNodeDisabled],
  )

  // react-arborist's Space opens or closes internal nodes and selects only leaves, replacing the
  // selection. Like a click, select the focused node, or add or remove it like a Ctrl-click in
  // the `multi-` modes. react-arborist handles the nodes that can't be selected.
  const handleKeyDown = (e: React.KeyboardEvent) => {
    const node = treeRef.current?.focusedNode
    if (e.key !== " " || !node?.isSelectable) return

    e.preventDefault()
    e.stopPropagation()

    if (!isMulti) {
      node.select()
    } else if (node.isSelected) {
      node.deselect()
    } else {
      node.selectMulti()
    }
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
      {/* Capture Space before react-arborist. */}
      <div ref={setArea} style={areaStyle} onKeyDownCapture={handleKeyDown}>
        <RowContext.Provider value={rowSettings}>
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
            {NodeRow}
          </Tree>
        </RowContext.Provider>
        {isEmpty && <EmptyMessage height={emptyHeight} />}
      </div>
    </div>
  )
}

function NodeRow({ node, style, dragHandle }: NodeRendererProps<NodeData>) {
  const { icons, selectInternalNodes, isNodeDisabled } = useContext(RowContext)
  const isDisabled = isNodeDisabled(node.id)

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
