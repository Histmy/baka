from pathlib import Path

import flet as ft

from gui import app_state
from gui.components.dialogs.rename_graph import RenameGraph
from gui.util.resource_path import resource_path


class GraphList:
    def __init__(self, page: ft.Page, state: app_state.AppState):
        self._page = page
        self._state = state

        self._edit_btn = ft.IconButton(
            icon=ft.Icons.EDIT,
            tooltip="Edit selected item",
            icon_color=ft.Colors.BLUE_GREY_400,
            on_click=self._edit_selected,
            disabled=True,
        )
        self._delete_btn = ft.IconButton(
            icon=ft.Icons.DELETE,
            tooltip="Delete selected item",
            icon_color=ft.Colors.BLUE_GREY_400,
            on_click=self._delete_selected,
            disabled=True,
        )

        self._list = ft.Column(expand=True, spacing=0)

        self._state.selected_graph.register(lambda: self._rebuild())

    # ── public widget ─────────────────────────────────────────────────────────

    def build(self) -> ft.Container:
        toolbar_row = ft.Row(
            [
                ft.IconButton(
                    icon=ft.Icons.ADD,
                    tooltip="Add graph",
                    icon_color=ft.Colors.BLUE_GREY_400,
                    on_click=self._add_graph,
                ),
                ft.Container(expand=True),
                self._edit_btn,
                self._delete_btn,
            ],
            spacing=0,
        )

        # Build list
        self._rebuild()

        return ft.Container(
            width=260,
            bgcolor=ft.Colors.BLUE_GREY_50,
            padding=ft.Padding.all(8),
            content=ft.Column(
                [
                    toolbar_row,
                    ft.Divider(height=1),
                    self._list,
                ],
                spacing=4,
                expand=True,
            ),
        )

    def deselect(self):
        self._state.selected_graph.set(None)

    def _rebuild(self):
        self._list.controls.clear()

        selected_graph = self._state.selected_graph.get()
        selected_id = selected_graph.id if selected_graph else None
        self._delete_btn.disabled = selected_id is None
        self._edit_btn.disabled = selected_id is None

        for graph in self._state.graphs:
            row = ft.GestureDetector(
                on_tap=lambda _, g=graph: self._state.selected_graph.set(g),
                content=ft.Container(
                    padding=ft.Padding.symmetric(vertical=10, horizontal=8),
                    bgcolor=ft.Colors.BLUE_200 if selected_id == graph.id else None,
                    border_radius=4,
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.TABLE_CHART, size=14, color=ft.Colors.BLUE_GREY_400),
                            ft.Text(graph.name, size=12),
                        ],
                        spacing=6,
                    ),
                ),
            )

            self._list.controls.append(row)

        self._page.update()

    def _add_graph(self):
        graph = app_state.Graph.new(name=f"New Graph {len(self._state.graphs) + 1}", tables=[])
        self._state.graphs.append(graph)
        self._state.dirty = True

        toml_path = Path(self._state.dir) / "graphs" / (graph.id + ".toml")
        template_path = resource_path(Path("gui") / "toml_templates" / "graph.toml")
        toml_path.write_text(template_path.read_text())

        self._state.selected_graph.set(graph)
        self._rebuild()

    def _edit_selected(self):
        selected_graph = self._state.selected_graph.get()
        if not selected_graph:
            self._snack("No graph selected!")
            return

        RenameGraph(self._page, selected_graph, lambda _: self._rebuild())

        # Open the edit dialog for the selected graph
        # (Implementation of the dialog is not shown here)
        # Example: EditGraphDialog(self._page, self._state, selected_graph).open()

    def _delete_selected(self):
        selected_graph = self._state.selected_graph.get()
        if not selected_graph:
            return

        graph = next((g for g in self._state.graphs if g.id == selected_graph.id), None)
        if graph:
            self._state.graphs.remove(graph)
            self._state.selected_graph.set(None)
            self._state.dirty = True

        self._rebuild()

    def _snack(self, msg: str):
        self._page.overlay.append(ft.SnackBar(ft.Text(msg), open=True))
        self._page.update()
