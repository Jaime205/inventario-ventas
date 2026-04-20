# views/historial_view.py
import customtkinter as ctk
from models.venta_model import venta_model

class HistorialView:
    """Vista del historial de ventas con búsqueda"""

    def __init__(self, parent):
        self.parent = parent
        self._build()
        self._cargar_ventas()

    def _build(self):
        top = ctk.CTkFrame(self.parent)
        top.pack(fill='x', padx=5, pady=5)

        ctk.CTkLabel(top, text='Historial de Ventas',
                     font=ctk.CTkFont(size=20, weight='bold')).pack(side='left', padx=10)

        self.folio_var = ctk.StringVar()
        entry = ctk.CTkEntry(top, textvariable=self.folio_var,
                             placeholder_text='Buscar por folio...', width=200)
        entry.pack(side='left', padx=10)
        entry.bind('<KeyRelease>', lambda e: self._buscar())

        ctk.CTkButton(top, text='Cancelar Seleccionada',
                      command=self._cancelar, fg_color='#D32F2F').pack(side='right', padx=5)

        self.lista = ctk.CTkScrollableFrame(self.parent)
        self.lista.pack(fill='both', expand=True, padx=5)

        self.selected_id = None

    def _cargar_ventas(self, ventas=None):
        for w in self.lista.winfo_children():
            w.destroy()

        ventas = ventas or venta_model.obtener_todas()
        cols  = ['Folio', 'Cliente', 'Total', 'Pago', 'Estado', 'Fecha']
        widths = [130, 180, 90, 100, 90, 170]

        # Encabezados
        h_row = ctk.CTkFrame(self.lista, fg_color='#1A237E')
        h_row.pack(fill='x', pady=(0,2))
        for c, w in zip(cols, widths):
            ctk.CTkLabel(h_row, text=c, width=w,
                         text_color='white', font=ctk.CTkFont(weight='bold')).pack(side='left', padx=2)

        for i, v in enumerate(ventas):
            color = '#1E1E2E' if i%2==0 else '#252535'
            estado_color = '#66BB6A' if v['estado']=='completada' else '#EF5350'
            row = ctk.CTkFrame(self.lista, fg_color=color)
            row.pack(fill='x', pady=1)

            vals = [v['folio'], v['cliente'], f"${v['total']:.2f}",
                    v['metodo_pago'], v['estado'],
                    str(v['created_at'])[:19]]
            for val, w in zip(vals, widths):
                tc = estado_color if val == v['estado'] else 'white'
                ctk.CTkLabel(row, text=val, width=w, text_color=tc).pack(side='left', padx=2)

            vid = v['id']
            row.bind('<Button-1>', lambda e, vid=vid: self._seleccionar(vid))

    def _seleccionar(self, venta_id):
        self.selected_id = venta_id

    def _buscar(self):
        folio = self.folio_var.get().strip()
        if folio:
            ventas = venta_model.buscar_por_folio(folio)
            self._cargar_ventas(ventas)
        else:
            self._cargar_ventas()

    def _cancelar(self):
        if self.selected_id:
            venta_model.cancelar_venta(self.selected_id)
            self.selected_id = None
            self._cargar_ventas()