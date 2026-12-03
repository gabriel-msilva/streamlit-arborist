import { FrontendRendererArgs } from "@streamlit/component-v2-lib"
import { darken, getLuminance, lighten, mix, transparentize } from "color2k"
import { useMemo } from "react"
import { NodeApi } from "react-arborist"

import styles from "./arborist.module.css"

export interface ComponentProps {
  args: Record<string, any>
  setStateValue: FrontendRendererArgs["setStateValue"]
}

// Set the theme colors that Streamlit derives but doesn't expose to v2 components as CSS
// variables, with the same derivation as `computeDerivedColors` in Streamlit's `getColors.ts`.
export function setThemeVariables(element: HTMLElement, themeElement: Element) {
  const style = getComputedStyle(themeElement)
  const bgColor = style.getPropertyValue("--st-background-color")
  const secondaryBg = style.getPropertyValue("--st-secondary-background-color")

  const bgMix = mix(bgColor, secondaryBg, 0.5)
  const darkenedBgMix100 =
    getLuminance(bgColor) > 0.5 ? darken(bgMix, 0.3) : lighten(bgMix, 0.6)

  element.style.setProperty(
    "--arborist-hover-color",
    transparentize(darkenedBgMix100, 0.85),
  )
  element.style.setProperty(
    "--arborist-selected-color",
    transparentize(darkenedBgMix100, 0.75),
  )
}

// Props that both trees pass to react-arborist.
export function sharedTreeProps(args: Record<string, any>) {
  return {
    // The visible label is hidden from screen readers, like Streamlit's widget labels.
    "aria-label": args["label"],
    // Sizes
    rowHeight: args["row_height"],
    overscanCount: args["overscan_count"],
    width: args["width"],
    height: args["height"],
    indent: args["indent"],
    paddingTop: args["padding_top"],
    paddingBottom: args["padding_bottom"],
    padding: args["padding"],
    // Config
    childrenAccessor: args["children_accessor"],
    idAccessor: args["id_accessor"],
    openByDefault: args["open_by_default"],
    initialOpenState: args["initial_open_state"],
    searchTerm: args["search_term"],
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

export interface Icons {
  open: string
  closed: string
  leaf: string
}

// Like Streamlit's `LabelVisibilityOptions`.
export enum LabelVisibility {
  Visible,
  Hidden,
  Collapsed,
}

// Like Streamlit's `labelVisibilityProtoValueToEnum`, for the `label_visibility` from Python.
export function labelVisibilityArgToEnum(value: string | undefined): LabelVisibility {
  switch (value) {
    case "hidden":
      return LabelVisibility.Hidden
    case "collapsed":
      return LabelVisibility.Collapsed
    default:
      return LabelVisibility.Visible
  }
}

// Like Streamlit's `WidgetLabel`.
export function WidgetLabel({
  label,
  labelVisibility,
}: {
  label: string
  labelVisibility: LabelVisibility
}) {
  return (
    <label
      className={styles.widgetLabel}
      style={{
        display: labelVisibility === LabelVisibility.Collapsed ? "none" : "flex",
        visibility: labelVisibility === LabelVisibility.Hidden ? "hidden" : "visible",
      }}
    >
      {/* The tree has the label as its accessible name, so screen readers skip the text. */}
      <span aria-hidden="true">{label}</span>
    </label>
  )
}

// Opens or closes internal nodes, and keeps leaf labels aligned with a spacer.
export function Chevron({ node }: { node: NodeApi<any> }) {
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
  root: NodeApi<any>,
  include: (node: NodeApi<any>) => boolean = () => true,
): string[] {
  const result: string[] = []
  const visit = (node: NodeApi<any>) => {
    if (ids.has(node.id) && include(node)) result.push(node.id)
    node.children?.forEach(visit)
  }

  root.children?.forEach(visit)

  return result
}

export function arraysEqual(a: string[], b: string[]): boolean {
  return a.length === b.length && a.every((value, i) => value === b[i])
}

export function renderIcon(node: NodeApi<any>, icons: Icons) {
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
