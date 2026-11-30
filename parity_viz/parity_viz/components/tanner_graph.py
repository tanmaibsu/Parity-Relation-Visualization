"""Tanner graph panel: bipartite view of parity/checksum relations.

Check nodes (parity + checksum) on the left, variable nodes (data bits) on
the right, edges connecting each check to the bits it covers. Rendered with
native Reflex SVG. All geometry/styling is precomputed in
AppState.tanner_graph_data; edges are faint by default and highlight on select.
"""

import reflex as rx

from ..state import AppState


def _collapsible_header(title, collapsed_var, on_click_handler) -> rx.Component:
    """Local copy of the sidebar collapsible header pattern."""
    return rx.box(
        rx.text(title),
        rx.text(
            "▼",
            class_name=rx.cond(
                collapsed_var, "chevron chevron-collapsed", "chevron"
            ),
        ),
        class_name=rx.cond(
            collapsed_var,
            "section-title section-title-collapsible section-title-collapsed",
            "section-title section-title-collapsible",
        ),
        on_click=on_click_handler,
    )


def _render_edge(edge: rx.Var[dict]) -> rx.Component:
    return rx.el.svg.line(
        x1=edge["x1"],
        y1=edge["y1"],
        x2=edge["x2"],
        y2=edge["y2"],
        stroke=edge["stroke"],
        stroke_width=edge["stroke_width"],
        stroke_opacity=edge["opacity"],
    )


def _render_check_node(node: rx.Var[dict]) -> rx.Component:
    return rx.el.svg.g(
        rx.el.svg.circle(
            cx=node["x"],
            cy=node["y"],
            r="7",
            fill=node["color"],
            fill_opacity=node["opacity"],
            stroke=node["stroke"],
            stroke_width=node["stroke_width"],
        ),
        rx.el.svg.text(
            node["id"],
            x=node["label_x"],
            y=node["y"],
            text_anchor="end",
            dominant_baseline="central",
            font_size="9px",
            fill="var(--text-secondary)",
            fill_opacity=node["opacity"],
        ),
        cursor="pointer",
        on_click=AppState.select_check(node["id"]),
    )


def _render_var_node(node: rx.Var[dict]) -> rx.Component:
    return rx.el.svg.g(
        rx.el.svg.circle(
            cx=node["x"],
            cy=node["y"],
            r="7",
            fill=node["color"],
            fill_opacity=node["opacity"],
            stroke=node["stroke"],
            stroke_width=node["stroke_width"],
        ),
        rx.el.svg.text(
            node["value_str"],
            x=node["x"],
            y=node["y"],
            text_anchor="middle",
            dominant_baseline="central",
            font_size="8px",
            font_weight="700",
            fill="#111827",
            fill_opacity=node["opacity"],
        ),
        rx.el.svg.text(
            node["id"],
            x=node["label_x"],
            y=node["y"],
            text_anchor="start",
            dominant_baseline="central",
            font_size="9px",
            fill="var(--text-secondary)",
            fill_opacity=node["opacity"],
        ),
        cursor="pointer",
        on_click=AppState.select_cell(node["r"], node["c"]),
    )


def _legend_dot(color: str, label: str) -> rx.Component:
    return rx.flex(
        rx.box(
            width="11px",
            height="11px",
            border_radius="50%",
            flex_shrink="0",
            background=color,
        ),
        rx.text(label, font_size="11px"),
        align_items="center",
        gap="5px",
    )


def tanner_graph_panel() -> rx.Component:
    """Collapsible sidebar panel rendering the Tanner graph."""
    return rx.box(
        _collapsible_header(
            "Tanner graph",
            AppState.collapsed_tanner,
            AppState.toggle_collapse_tanner,
        ),
        rx.cond(
            ~AppState.collapsed_tanner,
            rx.fragment(
                rx.flex(
                    _legend_dot("#60a5fa", "Parity check"),
                    _legend_dot("#22c55e", "Data bit"),
                    _legend_dot("#fde047", "Checksum"),
                    _legend_dot("#ef4444", "Index"),
                    _legend_dot("#d946ef", "Orientation"),
                    gap="12px",
                    flex_wrap="wrap",
                    margin_bottom="6px",
                ),
                rx.text(
                    "Click a check node = coverage · click a data node = reverse lookup",
                    font_size="11px",
                    color="var(--text-muted)",
                    margin_bottom="8px",
                ),
                rx.box(
                    rx.el.svg(
                        rx.foreach(AppState.tanner_edges, _render_edge),
                        rx.foreach(AppState.tanner_check_nodes, _render_check_node),
                        rx.foreach(AppState.tanner_var_nodes, _render_var_node),
                        view_box=AppState.tanner_view_box,
                        width="100%",
                        height=AppState.tanner_height.to(str) + "px",
                        preserve_aspect_ratio="xMidYMin meet",
                    ),
                    max_height="480px",
                    overflow="auto",
                ),
            ),
        ),
        class_name="section-card",
    )
