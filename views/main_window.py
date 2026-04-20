# views/main_window.py
import customtkinter as ctk
from views.productos_view import ProductosView
from views.ventas_view import VentasView
from views.historial_view import HistorialView
from config import APP_CONFIG

class MainWindow:
    """Ventana principal con navegación lateral"""

    def __init__(self):
        ctk.set_appearance_mode(APP_CONFIG['theme'])
        ctk.set_default_color_theme(APP_CONFIG['color'])

        self.root = ctk.CTk()
        self.root.title(APP_CONFIG['title'])
        self.root.geometry('1200x700')
        self.root.minsize(900, 600)

        self._build_layout()
        self._show_section('inventario')

    def _build_layout(self):
        """Construye el layout de 2 columnas: sidebar + contenido"""
        # Sidebar izquierdo
        self.sidebar = ctk.CTkFrame(self.root, width=200, corner_radius=0)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        # Área de contenido principal
        self.content = ctk.CTkFrame(self.root)
        self.content.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        # Logo / Título en sidebar
        ctk.CTkLabel(self.sidebar, text=' InvSys',
                     font=ctk.CTkFont(size=22, weight='bold')).pack(pady=20)

        # Botones de navegación
        nav_items = [
            ('Inventario',  'inventario'),
            ('Nueva Venta', 'venta'),
            ('Historial',   'historial'),
        ]
        self.nav_buttons = {}
        for label, key in nav_items:
            btn = ctk.CTkButton(
                self.sidebar, text=label, width=180,
                command=lambda k=key: self._show_section(k),
                corner_radius=8, height=45,
                font=ctk.CTkFont(size=14)
            )
            btn.pack(pady=5, padx=10)
            self.nav_buttons[key] = btn

        # Botón de tema en la parte inferior del sidebar
        ctk.CTkButton(
            self.sidebar, text=' Cambiar Tema',
            command=self._toggle_theme, width=180, height=35,
            fg_color='transparent', border_width=1
        ).pack(side='bottom', pady=15, padx=10)

    def _show_section(self, key):
        """Muestra la sección seleccionada en el área de contenido"""
        # Limpiar contenido actual
        for widget in self.content.winfo_children():
            widget.destroy()

        # Cargar la vista correspondiente
        if key == 'inventario':
            ProductosView(self.content)
        elif key == 'venta':
            VentasView(self.content)
        elif key == 'historial':
            HistorialView(self.content)

    def _toggle_theme(self):
        """Alterna entre tema oscuro y claro"""
        current = ctk.get_appearance_mode()
        new_mode = 'Light' if current == 'Dark' else 'Dark'
        ctk.set_appearance_mode(new_mode)

    def run(self):
        self.root.mainloop()