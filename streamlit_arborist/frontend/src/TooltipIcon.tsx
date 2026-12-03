import styles from "./arborist.module.css"
import Tooltip from "./Tooltip"

// Feather's `help-circle`, which Streamlit's `TooltipIcon` uses from `react-feather`.
function HelpCircleIcon() {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width="16"
      height="16"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      <circle cx="12" cy="12" r="10" />
      <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3" />
      <line x1="12" y1="17" x2="12.01" y2="17" />
    </svg>
  )
}

// Like Streamlit's `getHelpTooltipAriaLabel`.
export function getHelpTooltipAriaLabel(label?: string | null): string {
  const trimmed = label?.trim()
  return trimmed ? `Help for ${trimmed.replaceAll(/\s+/g, " ")}` : "Help"
}

// Like Streamlit's `TooltipIcon`.
export default function TooltipIcon({
  content,
  ariaLabel,
}: {
  content: string
  ariaLabel: string
}) {
  return (
    <span className={styles.tooltipIcon}>
      <Tooltip content={content}>
        <button type="button" className={styles.tooltipTrigger} aria-label={ariaLabel}>
          <HelpCircleIcon />
        </button>
      </Tooltip>
    </span>
  )
}
