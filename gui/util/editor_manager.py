from pathlib import Path
from typing import Optional

from gui import app_state
from gui.components.editor import Editor
from gui.components.graph_list import GraphList
from gui.components.left_side import LeftSide


class EditorManager:
    def __init__(self, state: app_state.AppState, tree: LeftSide, graph_list: GraphList, editor: Editor):
        self._state = state
        self._tree = tree
        self._graph_list = graph_list
        self._editor = editor

        self._current_element = None

        self._state.selected_graph.register(self._on_selected_graph_changed)
        self._tree.register_selection_listener(self._on_table_selected)

    def _on_selected_graph_changed(self):
        selected_graph = self._state.selected_graph.get()

        if selected_graph is None:
            return

        self._save_current_element()
        self._current_element = selected_graph
        self._tree.deselect()

        toml_path = Path(self._state.dir) / "graphs" / (selected_graph.id + ".toml")

        try:
            with open(toml_path, "r") as f:
                content = f.read()
        except FileNotFoundError:
            # TODO: Show the error somewhere
            self._editor.change_content("")
            return

        self._editor.change_content(content)

    def _on_table_selected(self, table_id: Optional[str]):
        table = next((t for t in self._state.tables if t.id == table_id), None)
        if table is None:
            return

        self._save_current_element()
        self._graph_list.deselect()
        self._current_element = table

        toml_path = Path(self._state.dir) / "tables" / (table.id + ".toml")

        try:
            with open(toml_path, "r") as f:
                content = f.read()
        except FileNotFoundError:
            # TODO: Show the error somewhere
            self._editor.change_content("")
            return

        self._editor.change_content(content)

    def _save_current_element(self):
        if self._current_element is None:
            return

        if isinstance(self._current_element, app_state.Graph):
            toml_path = Path(self._state.dir) / "graphs" / (self._current_element.id + ".toml")
        elif isinstance(self._current_element, app_state.Table):
            toml_path = Path(self._state.dir) / "tables" / (self._current_element.id + ".toml")
        else:
            return

        with open(toml_path, "w") as f:
            f.write(self._editor.get_content())

        self._state.dirty = True
