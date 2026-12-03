import React from "react"

import { SharedArgs } from "./args"
import styles from "./arborist.module.css"
import TooltipIcon, { getHelpTooltipAriaLabel } from "./TooltipIcon"

// Like Streamlit's `LabelVisibilityOptions`.
export enum LabelVisibility {
  Visible,
  Hidden,
  Collapsed,
}

// Like Streamlit's `labelVisibilityProtoValueToEnum`, for the `label_visibility` from Python.
export function labelVisibilityArgToEnum(
  value: SharedArgs["label_visibility"],
): LabelVisibility {
  switch (value) {
    case "hidden":
      return LabelVisibility.Hidden
    case "collapsed":
      return LabelVisibility.Collapsed
    default:
      return LabelVisibility.Visible
  }
}

interface WidgetLabelProps {
  label: string
  labelVisibility: LabelVisibility
  disabled?: boolean
  // Other elements inside the label, like a help icon.
  children?: React.ReactNode
}

// Like Streamlit's `WidgetLabel`.
export function WidgetLabel({
  label,
  labelVisibility,
  disabled = false,
  children,
}: WidgetLabelProps) {
  return (
    <label
      className={styles.widgetLabel}
      style={{
        color: disabled ? "var(--arborist-faded-text-40)" : undefined,
        display: labelVisibility === LabelVisibility.Collapsed ? "none" : "flex",
        visibility: labelVisibility === LabelVisibility.Hidden ? "hidden" : "visible",
      }}
    >
      {/* The tree has the label as its accessible name, so screen readers skip the text,
          but not the children, like the help icon. */}
      <span aria-hidden="true">{label}</span>
      {children}
    </label>
  )
}

// Like Streamlit's `WidgetLabelHelpIcon`.
export function WidgetLabelHelpIcon({
  content,
  label,
}: {
  content: string
  label: string
}) {
  return (
    <span className={styles.widgetLabelHelp}>
      <TooltipIcon content={content} ariaLabel={getHelpTooltipAriaLabel(label)} />
    </span>
  )
}
