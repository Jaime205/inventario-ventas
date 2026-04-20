# views/productos_view.py
import customtkinter as ctk
from models.producto_model import producto_model

class ProductosView:
    """Vista completa del inventario: lista, búsqueda, CRUD"""

    def __init__(self, parent):
        self.parent = parent
        self.productos = []
        self.selected_id = None
        self._build()
        self._cargar_productos()

    def _build(self):
        # ── BARRA SUPERIOR ──────────────────────────────────────────
        top_frame = ctk.CTkFrame(self.parent)
        top_frame.pack(fill='x', padx=5, pady=5)

        ctk.CTkLabel(top_frame, text='📋 Inventario de Productos',
                     font=ctk.CTkFont(size=20, weight='bold')).pack(side='left', padx=10)

        # Búsqueda
        self.search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(
            top_frame, textvariable=self.search_var,
            placeholder_text='🔍 Buscar por nombre, código...', width=300
        )
        search_entry.pack(side='left', padx=10)
        search_entry.bind('<KeyRelease>', lambda e: self._buscar())

        ctk.CTkButton(top_frame, text='+ Agregar', width=100,
                      command=self._abrir_formulario_nuevo).pack(side='right', padx=5)
        ctk.CTkButton(top_frame, text=' Editar', width=100,
                      command=self._editar_seleccionado,
                      fg_color='transparent', border_width=1).pack(side='right', padx=5)
        ctk.CTkButton(top_frame, text='🗑 Eliminar', width=100,
                      command=self._eliminar_seleccionado,
                      fg_color='#D32F2F').pack(side='right', padx=5)

        # ── TABLA 
        columns = ['Código', 'Nombre', 'Categoría', 'Costo', 'Precio', 'Stock', 'Unidad']
        col_widths = [90, 220, 120, 90, 90, 70, 70]

        table_frame = ctk.CTkScrollableFrame(self.parent)
        table_frame.pack(fill='both', expand=True, padx=5, pady=5)

        # Encabezados
        header_row = ctk.CTkFrame(table_frame, fg_color='#2E7D32')
        header_row.pack(fill='x', pady=(0,2))
        for col, w in zip(columns, col_widths):
            ctk.CTkLabel(header_row, text=col, width=w,
                         font=ctk.CTkFont(weight='bold'),
                         text_color='white').pack(side='left', padx=2)

        self.table_frame = table_frame
        self.rows_frame = ctk.CTkFrame(table_frame, fg_color='transparent')
        self.rows_frame.pack(fill='both', expand=True)

        # ── PANEL INFERIOR: ALERTA STOCK BAJO 
        self.alert_label = ctk.CTkLabel(
            self.parent, text='', text_color='#FF6B6B',
            font=ctk.CTkFont(size=13))
        self.alert_label.pack(side='bottom', pady=5)

    def _cargar_productos(self, termino=None):
        # Limpiar filas anteriores
        for w in self.rows_frame.winfo_children():
            w.destroy()

        # Obtener datos
        if termino:
            self.productos = producto_model.buscar(termino)
        else:
            self.productos = producto_model.obtener_todos()

        col_widths = [90, 220, 120, 90, 90, 70, 70]

        for i, prod in enumerate(self.productos):
            color = '#1E1E2E' if i % 2 == 0 else '#252535'
            row = ctk.CTkFrame(self.rows_frame, fg_color=color, height=35)
            row.pack(fill='x', pady=1)

            datos = [
                prod['codigo'],
                prod['nombre'],
                prod.get('categoria_nombre', '-'),
                f"${prod['precio_costo']:.2f}",
                f"${prod['precio_venta']:.2f}",
                str(prod['stock']),
                prod['unidad']
            ]

            for val, w in zip(datos, col_widths):
                # Stock bajo: resaltar en rojo
                color_txt = '#FF6B6B' if val == str(prod['stock']) and prod['stock'] <= prod['stock_minimo'] else 'white'
                ctk.CTkLabel(row, text=val, width=w,
                             text_color=color_txt).pack(side='left', padx=2)

            # Capturar ID al hacer clic
            pid = prod['id']
            row.bind('<Button-1>', lambda e, p=pid: self._seleccionar(p))

        # Alerta stock bajo
        stock_bajo = producto_model.obtener_stock_bajo()
        if stock_bajo:
            nombres = ', '.join(p['nombre'] for p in stock_bajo[:3])
            self.alert_label.configure(
                text=f'Stock bajo: {nombres}{" y más..." if len(stock_bajo)>3 else ""}'
            )

    def _seleccionar(self, producto_id):
        self.selected_id = producto_id

    def _buscar(self):
        termino = self.search_var.get().strip()
        self._cargar_productos(termino if termino else None)

    def _abrir_formulario_nuevo(self):
        self._abrir_formulario(None)

    def _editar_seleccionado(self):
        if self.selected_id:
            self._abrir_formulario(self.selected_id)

    def _abrir_formulario(self, producto_id):
        """Abre ventana de diálogo para crear/editar producto"""
        dialog = ctk.CTkToplevel(self.parent)
        dialog.title('Nuevo Producto' if not producto_id else 'Editar Producto')
        dialog.geometry('500x550')
        dialog.grab_set()  # Modal

        # Cargar datos si es edición
        prod = producto_model.obtener_por_id(producto_id) if producto_id else {}

        campos = [
            ('Código *',       'codigo',       prod.get('codigo', '')),
            ('Nombre *',       'nombre',       prod.get('nombre', '')),
            ('Descripción',    'descripcion',  prod.get('descripcion', '')),
            ('Precio Costo *', 'precio_costo', str(prod.get('precio_costo', '0.00'))),
            ('Precio Venta *', 'precio_venta', str(prod.get('precio_venta', '0.00'))),
            ('Stock *',        'stock',        str(prod.get('stock', '0'))),
            ('Stock Mínimo',   'stock_minimo', str(prod.get('stock_minimo', '5'))),
            ('Unidad',         'unidad',       prod.get('unidad', 'pieza')),
        ]

        entries = {}
        for label, key, default in campos:
            ctk.CTkLabel(dialog, text=label, anchor='w').pack(fill='x', padx=20, pady=(8,0))
            entry = ctk.CTkEntry(dialog)
            entry.insert(0, default)
            entry.pack(fill='x', padx=20, pady=2)
            entries[key] = entry

        def guardar():
            try:
                if producto_id:
                    producto_model.actualizar(
                        producto_id,
                        entries['nombre'].get(),
                        entries['descripcion'].get(),
                        1,  # categoria_id (simplificado)
                        float(entries['precio_costo'].get()),
                        float(entries['precio_venta'].get()),
                        int(entries['stock'].get()),
                        int(entries['stock_minimo'].get()),
                        entries['unidad'].get()
                    )
                else:
                    producto_model.crear(
                        entries['codigo'].get(),
                        entries['nombre'].get(),
                        entries['descripcion'].get(),
                        1,
                        float(entries['precio_costo'].get()),
                        float(entries['precio_venta'].get()),
                        int(entries['stock'].get())
                    )
                dialog.destroy()
                self._cargar_productos()
            except Exception as e:
                ctk.CTkLabel(dialog, text=f'Error: {e}',
                             text_color='red').pack()

        ctk.CTkButton(dialog, text=' Guardar', command=guardar).pack(pady=15)

    def _eliminar_seleccionado(self):
        if self.selected_id:
            producto_model.eliminar(self.selected_id)
            self.selected_id = None
            self._cargar_productos()