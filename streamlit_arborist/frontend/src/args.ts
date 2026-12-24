// The arguments that `streamlit_arborist/__init__.py` sends to the frontend, in one place.
// Python sends `None` as `null`.

// A node from Python: a JSON object with a string ID, and maybe a `name` and children,
// under the keys of `id_accessor` and `children_accessor`.
export type NodeData = { [key: string]: unknown }

export interface Icons {
  open: string
  closed: string
  leaf: string
}

// In the order of the parameters of `tree_view`.
export interface TreeArgs {
  data: NodeData[]
  icons: Icons
  // Sizes
  row_height: number
  // Streamlit sizes the element to `width`.
  height: number | "auto" | "content" | "stretch"
  indent: number
  overscan_count: number
  padding_top: number | null
  padding_bottom: number | null
  padding: number | null
  // Config
  children_accessor: string
  id_accessor: string
  open_by_default: boolean
  initial_open_state: Record<string, boolean> | null
  // Search
  search_term: string | null
}

export interface ViewArgs extends TreeArgs {
  widget: "view"
}

// The parameters that `tree_select` and `tree_checkbox` add, in their order.
export interface SharedArgs extends TreeArgs {
  label: string
  // Selection, after the selection parameters of each widget, like `default`
  // The IDs that `disable_select` disables, in tree order
  disable_select: string[]
  // Streamlit
  help: string | null
  disabled: boolean
  label_visibility: "visible" | "hidden" | "collapsed"
  // A new ID on runs where `on_change` changed the selection, so Streamlit renders the
  // component again even if the selection is the one it sent before
  revision: string | null
}

export interface SelectArgs extends SharedArgs {
  widget: "select"
  // Selection
  selection_mode: "single-leaf" | "single-node" | "multi-leaf" | "multi-node"
  // The current selection: the one in `st.session_state[key]`, or `default`, in tree order
  selection: string[]
}

export interface CheckboxArgs extends SharedArgs {
  widget: "checkbox"
  // Selection
  selection_mode: "multi-node" | "multi-leaf"
  cascade: boolean
  // The nodes that the current selection checks, in tree order
  checked: string[]
  indeterminate: string[]
}

export type Args = ViewArgs | SelectArgs | CheckboxArgs

// The component state that Python returns, with the IDs in tree order.
export type State = { selection: string[] }
