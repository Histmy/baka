from pathlib import Path

import docx
import flet as ft
import tomli_w

from graph_generator.main import make_split
from gui import app_state
from gui.util.shared_config import generate_shared_config
from word_replace.main import add_style, replace_placeholder_with_figure


class TemplateAndProcess:
    """Template selection and document processing panel."""

    def __init__(self, page: ft.Page, state: app_state.AppState):
        self._page = page
        self._state = state

        self._template_label = ft.Text(
            state.template.get() or "No template selected",
            size=12,
            color=ft.Colors.GREY_600,
            overflow=ft.TextOverflow.ELLIPSIS,
        )

        state.template.register_listener(self._change_template_label)

    def _change_template_label(self, value: str | None):
        self._template_label.value = value or "No template selected"
        self._template_label.update()

    # ── public widget ─────────────────────────────────────────────────────────

    def build(self) -> ft.Container:
        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=24, vertical=16),
            content=ft.Row(
                [
                    ft.Row(
                        [
                            ft.Button(
                                content="Select Template",
                                icon=ft.Icons.DESCRIPTION,
                                on_click=self._select_template,
                            ),
                            self._template_label,
                        ],
                        spacing=10,
                    ),
                    ft.Container(expand=True),
                    ft.Column(
                        [
                            ft.Button(
                                content="Process",
                                icon=ft.Icons.PLAY_ARROW,
                                bgcolor=ft.Colors.TEAL_700,
                                color=ft.Colors.WHITE,
                                on_click=self._process,
                            ),
                            ft.Button(
                                content="Render Graphs Only",
                                icon=ft.Icons.VIEW_COMFY,
                                bgcolor=ft.Colors.BLUE_700,
                                color=ft.Colors.WHITE,
                                on_click=self._render_graphs_only,
                            ),
                        ]
                    ),
                ],
                spacing=12,
            ),
        )

    # ── template picker ───────────────────────────────────────────────────────

    async def _select_template(self):
        files = await ft.FilePicker().pick_files(
            dialog_title="Select Template",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["docx"],
        )

        if files:
            path = files[0].path
            self._state.template.set(path)
            self._page.update()

    # ── process ───────────────────────────────────────────────────────────────

    def _setup_process(self):
        try:
            conf = generate_shared_config(self._state)
            path = Path(self._state.dir)
            conf_path = path / "shared_config.toml"
            with open(conf_path, "wb") as f:
                tomli_w.dump(conf, f)
        except Exception as exc:
            raise Exception(f"Failed to generate config: {exc}")

        output_base = path / "output"

        for graph in self._state.graphs:
            graph_path = path / "graphs" / (graph.id + ".toml")
            # Make copy and fill imported tables
            new_path = path / "graphs" / (graph.id + "_temp.toml")
            with open(new_path, "w") as f:
                tables = ",".join(f'"{t.name}"' for t in graph.tables)
                string = f"include_tables = [{tables}]\n"
                f.write(string)

                f.write(graph_path.read_text())

            try:
                make_split(str(conf_path), str(new_path), output_base / (graph.name + ".png"))
            except Exception as exc:
                raise Exception(f'Failed to generate graph "{graph.name}": {exc}')

    async def _process(self):
        template = self._state.template.get()

        if not template:
            self._snack("No template selected!", error=True)
            return
        file = await ft.FilePicker().save_file(
            dialog_title="Save Processed File",
            file_name="output.docx",
            allowed_extensions=["docx"],
        )

        if not file:
            return

        try:
            self._setup_process()
        except Exception as exc:
            self._dialog("Error", ft.Text(f"Graph generation failed: {exc}"))
            return

        try:
            doc = docx.Document(template)

            add_style(doc)

            replace_placeholder_with_figure(doc, Path(self._state.dir) / "output", "Figure", "Figure")

            doc.save(file)
        except Exception as exc:
            self._dialog("Error", ft.Text(f"Failed to generate document: {exc}"))
            return

        self._snack(f"Successfully saved to {file}")

    def _render_graphs_only(self):
        try:
            self._setup_process()
        except Exception as exc:
            self._dialog("Error", ft.Text(f"Failed to render graphs: {exc}"))
            return

        self._snack("Graphs rendered to output folder successfully.")

    # ── helpers ───────────────────────────────────────────────────────────────

    def _snack(self, msg: str, *, error: bool = False):
        self._page.overlay.append(
            ft.SnackBar(
                ft.Text(msg),
                bgcolor=ft.Colors.RED_700 if error else None,
                open=True,
            )
        )
        self._page.update()

    def _dialog(self, title: str, content: ft.Control):
        def close():
            dialog.open = False
            self._page.update()

        dialog = ft.AlertDialog(
            title=ft.Text(title), content=content, actions=[ft.Button(content="Close", on_click=lambda _: close())]
        )

        self._page.overlay.append(dialog)

        dialog.open = True
        self._page.update()
