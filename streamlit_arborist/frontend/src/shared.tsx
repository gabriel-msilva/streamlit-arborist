import { FrontendRendererArgs } from "@streamlit/component-v2-lib"
import { darken, getLuminance, lighten, mix, transparentize } from "color2k"
import { useMemo } from "react"
import { NodeApi } from "react-arborist"

import { Args, Icons, NodeData, SharedArgs, State } from "./args"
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

// Props that both trees pass to react-arborist.
// react-arborist takes `undefined`, not `null`, for its defaults.
export function sharedTreeProps(args: SharedArgs) {
  return {
    // The visible label is hidden from screen readers, like Streamlit's widget labels.
    "aria-label": args.label,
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
    // Selection
    initialOpenState: args.initial_open_state ?? undefined,
    // Search
    searchTerm: args.search_term ?? undefined,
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

// Opens or closes internal nodes, and keeps leaf labels aligned with a spacer.
export function Chevron({ node }: { node: NodeApi<NodeData> }) {
  if (!node.isInternal) {
    return <span className={styles.chevronSpacer} aria-hidden="true" />
  }

  return (
    <span
      className={styles.chevron}
      onClick={(e) => {
        e.stopPropagation()
        node.toggle()
      }}
      role="button"
      aria-label={node.isOpen ? "Collapse" : "Expand"}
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

export function renderIcon(node: NodeApi<NodeData>, icons: Icons) {
  let icon: string

  if (node.isLeaf) {
    icon = icons.leaf
  } else {
    icon = node.isOpen ? icons.open : icons.closed
  }

  const materialMatch = icon?.match(/^:material\/(.+):$/)
  if (materialMatch) {
    return (
      <span className={`material-symbols-rounded ${styles.icon}`}>
        {materialMatch[1]}
      </span>
    )
  }

  return <span className={styles.icon}>{icon}</span>
}
