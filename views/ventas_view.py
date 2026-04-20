# views/ventas_view.py
import customtkinter as ctk
from models.producto_model import producto_model
from models.venta_model import venta_model

class VentasView:

    def __init__(self, parent):
        self.parent = parent
        self.carrito = []
        self._selected_product = None
        self._build()

    def _build(self):
        ctk.CTkLabel(self.parent, text='🛒 Nueva Venta',
                     font=ctk.CTkFont(size=20, weight='bold')).pack(pady=10)

        main = ctk.CTkFrame(self.parent)
        main.pack(fill='both', expand=True, padx=5)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=1)

        left = ctk.CTkFrame(main)
        left.grid(row=0, column=0, sticky='nsew', padx=5)

        ctk.CTkLabel(left, text='Buscar Producto:').pack(anchor='w', padx=5, pady=5)

        self.buscar_var = ctk.StringVar()
        buscar_entry = ctk.CTkEntry(left, textvariable=self.buscar_var,
                                    placeholder_text='Nombre o código...')
        buscar_entry.pack(fill='x', padx=5)
        buscar_entry.bind('<KeyRelease>', lambda e: self._buscar_producto())

        self.lista_productos = ctk.CTkScrollableFrame(left, height=300)
        self.lista_productos.pack(fill='both', expand=True, padx=5, pady=5)

        ctk.CTkLabel(left, text='Cantidad:').pack(anchor='w', padx=5)
        self.cant_var = ctk.StringVar(value='1')
        ctk.CTkEntry(left, textvariable=self.cant_var, width=80).pack(anchor='w', padx=5)

        ctk.CTkButton(left, text='➕ Agregar al carrito',
                      command=self._agregar_al_carrito).pack(pady=8, padx=5, fill='x')

        right = ctk.CTkFrame(main)
        right.grid(row=0, column=1, sticky='nsew', padx=5)

        ctk.CTkLabel(right, text='Carrito',
                     font=ctk.CTkFont(weight='bold')).pack(pady=5)

        self.carrito_frame = ctk.CTkScrollableFrame(right, height=280)
        self.carrito_frame.pack(fill='both', expand=True, padx=5)

        self.total_label = ctk.CTkLabel(right, text='Total: $0.00',
                                         font=ctk.CTkFont(size=16, weight='bold'))
        self.total_label.pack(pady=5)

        ctk.CTkLabel(right, text='Cliente:').pack(anchor='w', padx=5)
        self.cliente_var = ctk.StringVar(value='Público General')
        ctk.CTkEntry(right, textvariable=self.cliente_var).pack(fill='x', padx=5)

        ctk.CTkLabel(right, text='Método de pago:').pack(anchor='w', padx=5)
        self.pago_var = ctk.StringVar(value='efectivo')
        ctk.CTkOptionMenu(right, values=['efectivo','tarjeta','transferencia'],
                          variable=self.pago_var).pack(fill='x', padx=5, pady=3)

        ctk.CTkButton(right, text='COBRAR',
                      command=self._cobrar,
                      height=45,
                      font=ctk.CTkFont(size=16, weight='bold'),
                      fg_color='#2E7D32').pack(fill='x', padx=5, pady=8)

        self._buscar_producto()

    def _buscar_producto(self):
        termino = self.buscar_var.get().strip()

        if termino:
            prods = producto_model.buscar(termino)
        else:
            prods = producto_model.obtener_todos()

        for w in self.lista_productos.winfo_children():
            w.destroy()

        self._selected_product = None

        for prod in prods:
            row = ctk.CTkFrame(self.lista_productos)
            row.pack(fill='x', pady=1)

            label = ctk.CTkLabel(
                row,
                text=f"{prod['codigo']} | {prod['nombre']} | Stock:{prod['stock']} | ${prod['precio_venta']:.2f}",
                anchor='w'
            )
            label.pack(side='left', padx=5)

            # MODIFICADO: ahora sí detecta bien el clic y guarda el producto
            def seleccionar(event, p=prod, r=row):
                self._selected_product = p

                # MODIFICADO: resalta el producto seleccionado
                for child in self.lista_productos.winfo_children():
                    child.configure(fg_color='transparent')

                r.configure(fg_color='#1f6aa5')

            # MODIFICADO: bind en fila y texto
            row.bind('<Button-1>', seleccionar)
            label.bind('<Button-1>', seleccionar)

    def _agregar_al_carrito(self):
        if not self._selected_product:
            return

        try:
            cantidad = int(self.cant_var.get())
        except ValueError:
            return

        if cantidad <= 0 or cantidad > self._selected_product['stock']:
            return

        item = {
            'producto_id': self._selected_product['id'],
            'nombre': self._selected_product['nombre'],
            'cantidad': cantidad,
            'precio_unit': float(self._selected_product['precio_venta'])
        }

        self.carrito.append(item)
        self._actualizar_carrito()

    def _actualizar_carrito(self):
        for w in self.carrito_frame.winfo_children():
            w.destroy()

        total = 0

        for item in self.carrito:
            sub = item['cantidad'] * item['precio_unit']
            total += sub

            ctk.CTkLabel(
                self.carrito_frame,
                text=f"{item['nombre']} x{item['cantidad']} = ${sub:.2f}",
                anchor='w'
            ).pack(fill='x', padx=5)

        self.total_label.configure(text=f'Total: ${total:.2f}')

    def _cobrar(self):
        if not self.carrito:
            return

        try:
            venta_id, folio = venta_model.crear_venta(
                self.carrito,
                cliente=self.cliente_var.get(),
                metodo_pago=self.pago_var.get()
            )

            self.carrito = []
            self._actualizar_carrito()
            self.total_label.configure(text=f'Venta {folio} registrada')

        except Exception as e:
            self.total_label.configure(text=f'Error: {e}')