import {
  autoUpdate,
  flip,
  hide,
  offset,
  shift,
  useFloating,
} from "@floating-ui/react-dom"
import React, { useCallback, useEffect, useId, useRef, useState } from "react"

import styles from "./arborist.module.css"

// Like Streamlit's `useTooltipTriggerState` delays.
const OPEN_DELAY_MS = 200
const CLOSE_DELAY_MS = 300

// Like Streamlit's `SHIFT_VIEWPORT_PADDING`.
const VIEWPORT_PADDING_PX = 8

interface TooltipProps {
  content: React.ReactNode
  children: React.ReactNode
}

// Like Streamlit's `Tooltip`, above its trigger with their right edges aligned
// (`Placement.TOP_RIGHT`). It opens on hover after a delay, and at once on keyboard focus or
// a tap. Streamlit renders it in a portal, but it stays here, where the component's styles
// apply: like Streamlit's, its fixed position keeps scrolling containers from clipping it.
export default function Tooltip({ content, children }: TooltipProps) {
  const tooltipId = useId()
  const [isOpen, setIsOpen] = useState(false)
  const timeoutRef = useRef<number | undefined>(undefined)

  // Like Streamlit's `TriggerArea`, focus from the keyboard or a tap keeps it open while the
  // pointer leaves, and focus from a mouse click leaves it to hover.
  const isHeldOpenByFocusRef = useRef(false)
  const pointerTypeRef = useRef<string | null>(null)

  // Like Streamlit's `useFloatingOverlay`.
  const { refs, floatingStyles, middlewareData } = useFloating({
    open: isOpen,
    placement: "top-end",
    strategy: "fixed",
    whileElementsMounted: autoUpdate,
    middleware: [
      offset(10),
      flip(),
      shift({ padding: VIEWPORT_PADDING_PX }),
      hide({ strategy: "referenceHidden" }),
    ],
  })

  // Like Streamlit's `useFloatingOverlay`, wrap the setters to use them as callback refs.
  const setReference = useCallback(
    (node: HTMLElement | null) => refs.setReference(node),
    [refs],
  )
  const setFloating = useCallback(
    (node: HTMLElement | null) => refs.setFloating(node),
    [refs],
  )

  const setOpenAfter = (open: boolean, delayMs: number) => {
    window.clearTimeout(timeoutRef.current)
    timeoutRef.current = window.setTimeout(() => setIsOpen(open), delayMs)
  }

  const setOpenNow = (open: boolean) => {
    window.clearTimeout(timeoutRef.current)
    setIsOpen(open)
  }

  useEffect(() => () => window.clearTimeout(timeoutRef.current), [])

  // Close on Escape, so the tooltip can be dismissed without moving the pointer or focus
  // (WCAG 1.4.13, Content on Hover or Focus). Like Streamlit, don't stop the event, so other
  // handlers still see it.
  useEffect(() => {
    if (!isOpen) return

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        window.clearTimeout(timeoutRef.current)
        setIsOpen(false)
      }
    }

    document.addEventListener("keydown", handleKeyDown, true)
    return () => document.removeEventListener("keydown", handleKeyDown, true)
  }, [isOpen])

  // Like Streamlit, hide it while its trigger is scrolled out of view.
  const isTriggerHidden = middlewareData.hide?.referenceHidden ?? false

  return (
    <>
      <span
        ref={setReference}
        className={styles.tooltipTriggerArea}
        aria-describedby={isOpen ? tooltipId : undefined}
        onPointerEnter={() => setOpenAfter(true, OPEN_DELAY_MS)}
        onPointerLeave={() => {
          if (!isHeldOpenByFocusRef.current) setOpenAfter(false, CLOSE_DELAY_MS)
        }}
        onPointerDownCapture={(e) => {
          pointerTypeRef.current = e.pointerType
        }}
        onPointerCancelCapture={() => {
          pointerTypeRef.current = null
        }}
        onClickCapture={() => {
          pointerTypeRef.current = null
        }}
        onFocus={(e) => {
          isHeldOpenByFocusRef.current =
            e.target.matches(":focus-visible") || pointerTypeRef.current === "touch"
          if (isHeldOpenByFocusRef.current) setOpenNow(true)
        }}
        onBlur={() => {
          isHeldOpenByFocusRef.current = false
          pointerTypeRef.current = null
          setOpenNow(false)
        }}
      >
        {children}
      </span>
      {isOpen && (
        <span
          ref={setFloating}
          id={tooltipId}
          role="tooltip"
          className={styles.tooltip}
          style={{
            ...floatingStyles,
            visibility: isTriggerHidden ? "hidden" : "visible",
          }}
          // Moving the pointer onto the tooltip keeps it open.
          onPointerEnter={() => window.clearTimeout(timeoutRef.current)}
          onPointerLeave={() => setOpenAfter(false, CLOSE_DELAY_MS)}
        >
          {content}
        </span>
      )}
    </>
  )
}
