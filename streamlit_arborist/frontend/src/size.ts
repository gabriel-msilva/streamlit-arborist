import {
  CSSProperties,
  RefObject,
  useCallback,
  useEffect,
  useLayoutEffect,
  useState,
} from "react"
import { TreeApi } from "react-arborist"

import { NodeData, TreeArgs } from "./args"

// Like the heights of `st.dataframe`
const AUTO_MAX_ROWS = 10
const STRETCH_MIN_ROWS = 3

// react-arborist renders every row within its height, even outside the screen, so without a
// cap, `"content"` would render all the visible rows of a large tree at once.
const CONTENT_MAX_HEIGHT = 10_000

// react-arborist only renders the rows in view, so it needs the tree's height in pixels.
export function useTreeHeight(
  args: TreeArgs,
  data: NodeData[],
  treeRef: RefObject<TreeApi<NodeData> | undefined>,
) {
  // Like react-arborist, `padding` overrides the others.
  const paddingTop = args.padding ?? args.padding_top ?? 0
  const paddingBottom = args.padding ?? args.padding_bottom ?? 0
  const rowsHeight = (rows: number) =>
    rows * args.row_height + paddingTop + paddingBottom

  // Opening and closing nodes, searching and new data change the visible rows, so count
  // them after those renders. react-arborist only reports opening and closing, and reads
  // `initialOpenState` only when it mounts.
  const [visibleRows, setVisibleRows] = useState(0)
  const [toggleCount, setToggleCount] = useState(0)
  const handleToggle = useCallback(() => setToggleCount((count) => count + 1), [])

  useLayoutEffect(() => {
    setVisibleRows(treeRef.current?.visibleNodes.length ?? 0)
  }, [treeRef, toggleCount, data, args.search_term, args.open_by_default])

  // With `"stretch"` and pixels, Streamlit sizes the element, and the tree fills it under the
  // label.
  const fillsElement = args.height === "stretch" || typeof args.height === "number"
  const [area, setArea] = useState<HTMLDivElement | null>(null)
  const [areaHeight, setAreaHeight] = useState(0)

  useEffect(() => {
    if (!fillsElement || !area) return

    const observer = new ResizeObserver(([entry]) =>
      setAreaHeight(entry.contentRect.height),
    )
    observer.observe(area)

    return () => observer.disconnect()
  }, [fillsElement, area])

  // Without rows, like an empty `st.table`, the tree keeps a row for its empty message.
  const isEmpty = visibleRows === 0
  const shownRows = Math.max(visibleRows, 1)

  let height: number
  if (args.height === "auto") {
    height = rowsHeight(Math.min(shownRows, AUTO_MAX_ROWS))
  } else if (args.height === "content") {
    height = Math.min(rowsHeight(shownRows), CONTENT_MAX_HEIGHT)
  } else if (args.height === "stretch") {
    height = Math.max(areaHeight, rowsHeight(STRETCH_MIN_ROWS))
  } else {
    height = areaHeight
  }

  const rootStyle: CSSProperties | undefined = fillsElement
    ? { display: "flex", flexDirection: "column", height: "100%" }
    : undefined

  // Without a parent of fixed height, `"stretch"` keeps its minimum height.
  // The empty message is placed over the tree.
  const areaStyle: CSSProperties = fillsElement
    ? {
        position: "relative",
        flex: "1 1 0",
        minHeight: args.height === "stretch" ? rowsHeight(STRETCH_MIN_ROWS) : 0,
      }
    : { position: "relative" }

  return {
    height,
    handleToggle,
    rootStyle,
    setArea,
    areaStyle,
    isEmpty,
    emptyHeight: rowsHeight(1),
  }
}
