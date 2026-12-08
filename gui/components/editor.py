import flet as ft
import flet_code_editor_dsl as ce

from gui import app_state

TOML_RULES = [
    # Table headers
    ce.HighlightRule(r"^\s*\[\[?[^\]]+\]\]?", "#DCDCAA"),
    # Strings and comments, matched together to handle overlap
    ce.HighlightRule(r'"(?:[^"\\]|\\.)*"|\'[^\']*\'', "#CE9178"),
    ce.HighlightRule(r"#.*$", "#6A9955"),
    # Keys
    ce.HighlightRule(r"[a-zA-Z0-9_.-]+(?=\s*=)", "#9CDCFE"),
    # Booleans
    ce.HighlightRule(r"\b(true|false)\b", "#569CD6"),
    # Numbers
    ce.HighlightRule(r"[-+]?\b\d[\d_]*(?:\.\d+)?\b", "#B5CEA8"),
    # Operators
    ce.HighlightRule(r"[=,]", "#D4D4D4"),
]


class Editor:
    def __init__(self, page: ft.Page, state: app_state.AppState):
        self._page = page
        self._state = state
        self._toml_rules = TOML_RULES

        self._editor = ce.EditorRegex(
            value='[test]\nname = "hello"\ncount = 42\n',
            rules=TOML_RULES,
            default_color="#D4D4D4",
            background_color="#1E1E1E",
            expand=True,
        )

    def build(self):
        return ft.Container(
            content=self._editor,
            expand=True,
            padding=ft.Padding.all(10),
        )

    def change_content(self, new_content: str):
        """Update the content of the editor with new text."""
        # Assuming the editor instance is stored as self._editor
        self._editor.value = new_content
        self._editor.update()

    def get_content(self) -> str:
        """Retrieve the current content of the editor."""
        return self._editor.value
