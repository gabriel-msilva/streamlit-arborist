import { FrontendRendererArgs } from "@streamlit/component-v2-lib"
import { darken, getLuminance, lighten, mix, transparentize } from "color2k"
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef } from "react"
import { NodeApi } from "react-arborist"

import { Args, Icons, NodeData, State, TreeArgs } from "./args"
import styles from "./arborist.module.css"

export interface ComponentProps<A extends Args = Args> {
  args: A
  setStateValue: FrontendRendererArgs<State, A>["setStateValue"]
}

// Set the theme colors that Streamlit derives but doesn't expose to v2 components as CSS
// variables, with the same derivation as `computeDerivedColors` in Streamlit's `getColors.ts`.
export function setThemeVariables(element: HTMLElement, themeElement: Element) {
  const style = getComputedStyle(themeElement)
  const bgColor = style.getPropertyValue("--st-background-color")
  const secondaryBg = style.getPropertyValue("--st-secondary-background-color")
  const textColor = style.getPropertyValue("--st-text-color")

  const hasLightBackground = getLuminance(bgColor) > 0.5

  const bgMix = mix(bgColor, secondaryBg, 0.5)
  const darkenedBgMix100 = hasLightBackground ? darken(bgMix, 0.3) : lighten(bgMix, 0.6)

  element.style.setProperty(
    "--arborist-hover-color",
    transparentize(darkenedBgMix100, 0.85),
  )
  element.style.setProperty(
    "--arborist-selected-color",
    transparentize(darkenedBgMix100, 0.75),
  )

  // Like Streamlit's `lightenedBg05`, for unchecked checkboxes.
  element.style.setProperty("--arborist-lightened-bg-05", lighten(bgColor, 0.025))

  // Like Streamlit's `fadedText40` and `fadedText60`, for disabled widgets and the help icon.
  element.style.setProperty("--arborist-faded-text-40", transparentize(textColor, 0.6))
  element.style.setProperty("--arborist-faded-text-60", transparentize(textColor, 0.4))

  // Like Streamlit's `StyledTooltipContentWrapper`.
  element.style.setProperty(
    "--arborist-tooltip-background-color",
    hasLightBackground ? bgColor : secondaryBg,
  )
}

// The default of the contexts that give rows their icons.
export const NO_ICONS: Icons = { open: "", closed: "", leaf: "" }

// Props that all trees pass to react-arborist.
// react-arborist takes `undefined`, not `null`, for its defaults.
// It rebuilds its whole node index when any prop changes identity, so objects stay stable
// across reruns that send the same values.
export function useSharedTreeProps(args: TreeArgs) {
  const initialOpenState = useStableValue(args.initial_open_state)

  return {
    // Sizes
    rowHeight: args.row_height,
    // Streamlit sizes the element to `width`.
    width: "100%",
    indent: args.indent,
    overscanCount: args.overscan_count,
    paddingTop: args.padding_top ?? undefined,
    paddingBottom: args.padding_bottom ?? undefined,
    padding: args.padding ?? undefined,
    // Config
    childrenAccessor: args.children_accessor,
    idAccessor: args.id_accessor,
    openByDefault: args.open_by_default,
    initialOpenState: initialOpenState ?? undefined,
    // Search
    searchTerm: args.search_term ?? undefined,
    searchMatch: matchesLabel,
    // Only single selection, and no editing or drag and drop
    disableMultiSelection: true,
    disableEdit: true,
    disableDrag: true,
    disableDrop: true,
  }
}

// Streamlit parses all args again when any of them changes, so unchanged values
// get new object identities. Keep the previous reference while the contents are
// unchanged so memos and effects don't re-run.
export function useStableValue<T>(value: T): T {
  const key = useMemo(() => JSON.stringify(value), [value])
  // eslint-disable-next-line react-hooks/exhaustive-deps
  return useMemo(() => value, [key])
}

// Python sends the current state: the user's own changes once their rerun gets them, or a
// value that the app assigned through `st.session_state[key]`, with a new `revision` if
// `on_change` assigned it.
// Show it, unless the user made newer changes that Python hasn't got yet.
export function useSyncedState(
  state: string[],
  revision: string | null,
  apply: (state: string[]) => void,
) {
  // The state shown, and the changes sent to Python that it hasn't sent back yet, in order.
  const currentRef = useRef(state)
  const pendingRef = useRef<string[][]>([])

  const applyRef = useRef(apply)
  useLayoutEffect(() => {
    applyRef.current = apply
  })

  // React renders the new arguments from Streamlit synchronously, and then runs this effect in
  // the same task, so the browser never paints them with the old state. That depends on how
  // Streamlit calls the renderer: if a frame ever shows the old state, use `useLayoutEffect`.
  useEffect(() => {
    const pending = pendingRef.current
    const index = pending.findIndex((sent) => arraysEqual(sent, state))
    if (index >= 0) {
      pending.splice(0, index + 1)
      if (pending.length > 0) return
    }

    if (arraysEqual(state, currentRef.current)) return

    pendingRef.current = []
    currentRef.current = state
    applyRef.current(state)
  }, [state, revision])

  // Record a change before sending it to Python.
  const record = useCallback((next: string[]) => {
    currentRef.current = next
    pendingRef.current.push(next)
  }, [])

  return { currentRef, record }
}

// Like an empty `st.table`, over the tree's first row, when no row is shown.
export function EmptyMessage({ height }: { height: number }) {
  return (
    <div className={styles.empty} style={{ height }}>
      empty
    </div>
  )
}

// Opens or closes internal nodes, and keeps leaf labels aligned with a spacer.
export function Chevron({ node }: { node: NodeApi<NodeData> }) {
  if (!node.isInternal) {
    return <span className={styles.chevronSpacer} aria-hidden="true" />
  }

  // Only for the mouse, like the arrows in react-arborist's demos: screen readers hear whether
  // the row is open, and the arrow keys open and close it.
  return (
    <span
      className={styles.chevron}
      // Without selecting the node, unlike a click on its row, but moving the focus there.
      onClick={(e) => {
        e.stopPropagation()
        node.focus()
        node.toggle()
      }}
      aria-hidden="true"
    >
      <span className="material-symbols-rounded">chevron_forward</span>
    </span>
  )
}

export function inTreeOrder(
  ids: Set<string>,
  root: NodeApi<NodeData>,
  include: (node: NodeApi<NodeData>) => boolean = () => true,
): string[] {
  const result: string[] = []
  const visit = (node: NodeApi<NodeData>) => {
    if (ids.has(node.id) && include(node)) result.push(node.id)
    node.children?.forEach(visit)
  }

  root.children?.forEach(visit)

  return result
}

export function arraysEqual(a: string[], b: string[]): boolean {
  return a.length === b.length && a.every((value, i) => value === b[i])
}

// Like react-arborist's default node renderer, show the name, or the ID without one.
export function nodeLabel(node: NodeApi<NodeData>): string {
  return node.data.name ? String(node.data.name) : node.id
}

// react-arborist matches the search term against all values of the node data, including its ID
// and children, so match the label that the row shows instead.
function matchesLabel(node: NodeApi<NodeData>, term: string): boolean {
  return nodeLabel(node).toLocaleLowerCase().includes(term.toLocaleLowerCase())
}

export function renderIcon(node: NodeApi<NodeData>, icons: Icons) {
  let icon: string

  if (node.isLeaf) {
    icon = icons.leaf
  } else {
    icon = node.isOpen ? icons.open : icons.closed
  }

  // Hidden from screen readers, which would read a Material icon by its name, like Streamlit's
  // emoji icons.
  const materialMatch = icon.match(/^:material\/(.+):$/)
  if (materialMatch) {
    return (
      <span className={`material-symbols-rounded ${styles.icon}`} aria-hidden="true">
        {materialMatch[1]}
      </span>
    )
  }

  return (
    <span className={styles.icon} aria-hidden="true">
      {icon}
    </span>
  )
}
