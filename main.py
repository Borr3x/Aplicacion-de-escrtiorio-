"""Punto de entrada principal de la aplicación Consultorio Médico."""

from __future__ import annotations

import ctypes
import tkinter as tk
from pathlib import Path
import sys

# Mejora nitidez en pantallas Windows con escala DPI > 100%
if sys.platform.startswith("win"):
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

# Asegura que el directorio raíz del proyecto esté en sys.path
PROYECTO_DIR = Path(__file__).resolve().parent
if str(PROYECTO_DIR) not in sys.path:
    sys.path.insert(0, str(PROYECTO_DIR))

from models import UsuarioSistema
from services.container import AppContainer
from ui import LoginWindow, MainWindow, ThemeManager


class ConsultorioApp:
    """Controlador de ciclo de vida entre LoginWindow y MainWindow."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        icono_path = PROYECTO_DIR / "assets" / "consultorio.ico"
        if icono_path.exists():
            try:
                self.root.iconbitmap(default=str(icono_path))
            except tk.TclError:
                pass
        self.container = AppContainer()
        self.theme_manager = ThemeManager(self.root, tema_inicial="claro")
        self._vista_actual: tk.Widget | None = None
        self._mostrar_login()

    def _limpiar_ventana(self) -> None:
        if self._vista_actual is not None:
            self._vista_actual.destroy()
            self._vista_actual = None

    def _mostrar_login(self) -> None:
        self._limpiar_ventana()
        self.root.config(menu="")
        self._vista_actual = LoginWindow(
            root=self.root,
            container=self.container,
            theme_manager=self.theme_manager,
            on_login_success=self._mostrar_principal,
        )

    def _mostrar_principal(self, usuario: UsuarioSistema) -> None:
        self._limpiar_ventana()
        self._vista_actual = MainWindow(
            root=self.root,
            container=self.container,
            theme_manager=self.theme_manager,
            usuario=usuario,
            on_logout=self._mostrar_login,
        )

    def ejecutar(self) -> None:
        self.root.mainloop()


def main() -> None:
    app = ConsultorioApp()
    app.ejecutar()


if __name__ == "__main__":
    main()
