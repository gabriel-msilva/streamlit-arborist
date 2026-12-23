import { FrontendRenderer, FrontendRendererArgs } from "@streamlit/component-v2-lib"
import React, { StrictMode } from "react"
import { createRoot, Root } from "react-dom/client"

import { Args, State } from "./args"
import "./material-symbols.css"
import { ComponentProps, setThemeVariables } from "./shared"
import TreeCheckbox from "./TreeCheckbox"
import TreeSelect from "./TreeSelect"
import TreeView from "./TreeView"

function Router({ args, setStateValue }: ComponentProps): React.ReactElement {
  switch (args.widget) {
    case "view":
      return <TreeView args={args} setStateValue={setStateValue} />
    case "select":
      return <TreeSelect args={args} setStateValue={setStateValue} />
    case "checkbox":
      return <TreeCheckbox args={args} setStateValue={setStateValue} />
    default:
      throw new Error(`Unknown widget type: ${(args as { widget: unknown }).widget}`)
  }
}

// Streamlit calls the renderer again when the args or the theme change, so reuse
// each component instance's React root.
const reactRoots: WeakMap<FrontendRendererArgs["parentElement"], Root> = new WeakMap()

const renderer: FrontendRenderer<State, Args> = ({
  data,
  parentElement,
  setStateValue,
}) => {
  const rootElement = parentElement.querySelector(".react-root")

  if (!rootElement) {
    throw new Error("React root element not found")
  }

  let reactRoot = reactRoots.get(parentElement)

  if (!reactRoot) {
    reactRoot = createRoot(rootElement)
    reactRoots.set(parentElement, reactRoot)
  }

  // Fill the element, which Streamlit sizes to `width` and `height`, through the `div`s that
  // it wraps the HTML in.
  for (
    let element = rootElement as HTMLElement | null;
    element && element !== parentElement;
    element = element.parentElement
  ) {
    element.style.height = "100%"
  }

  // The theme's CSS custom properties are set on an ancestor of the shadow host.
  const host = parentElement instanceof ShadowRoot ? parentElement.host : parentElement
  setThemeVariables(rootElement as HTMLElement, host)

  reactRoot.render(
    <StrictMode>
      <Router args={data} setStateValue={setStateValue} />
    </StrictMode>,
  )

  return () => {
    reactRoots.get(parentElement)?.unmount()
    reactRoots.delete(parentElement)
  }
}

export default renderer
