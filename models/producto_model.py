# models/producto_model.py
from models.database import db

class ProductoModel:
    """CRUD completo para la tabla productos"""

    # ── CREATE 
    def crear(self, codigo, nombre, descripcion, categoria_id,
              precio_costo, precio_venta, stock, stock_minimo=5, unidad='pieza'):
        query = '''
            INSERT INTO productos
            (codigo, nombre, descripcion, categoria_id, precio_costo,
             precio_venta, stock, stock_minimo, unidad)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        '''
        params = (codigo, nombre, descripcion, categoria_id,
                  precio_costo, precio_venta, stock, stock_minimo, unidad)
        nuevo_id = db.execute_query(query, params)
        return nuevo_id

    # ── READ 
    def obtener_todos(self):
        query = '''
            SELECT p.*, c.nombre AS categoria_nombre
            FROM productos p
            LEFT JOIN categorias c ON p.categoria_id = c.id
            WHERE p.activo = TRUE
            ORDER BY p.nombre
        '''
        return db.execute_query(query, fetch=True)

    def obtener_por_id(self, producto_id):
        query = 'SELECT * FROM productos WHERE id = %s'
        results = db.execute_query(query, (producto_id,), fetch=True)
        return results[0] if results else None

    def buscar(self, termino):
        """Búsqueda por nombre, código o descripción"""
        query = '''
            SELECT p.*, c.nombre AS categoria_nombre
            FROM productos p
            LEFT JOIN categorias c ON p.categoria_id = c.id
            WHERE p.activo = TRUE AND (
                p.nombre      LIKE %s OR
                p.codigo      LIKE %s OR
                p.descripcion LIKE %s
            )
            ORDER BY p.nombre
        '''
        patron = f'%{termino}%'
        return db.execute_query(query, (patron, patron, patron), fetch=True)

    def obtener_stock_bajo(self):
        """Productos con stock menor al mínimo (alerta)"""
        query = '''
            SELECT * FROM productos
            WHERE activo = TRUE AND stock <= stock_minimo
            ORDER BY stock ASC
        '''
        return db.execute_query(query, fetch=True)

    # ── UPDATE 
    def actualizar(self, producto_id, nombre, descripcion, categoria_id,
                   precio_costo, precio_venta, stock, stock_minimo, unidad):
        query = '''
            UPDATE productos SET
                nombre=%s, descripcion=%s, categoria_id=%s,
                precio_costo=%s, precio_venta=%s, stock=%s,
                stock_minimo=%s, unidad=%s
            WHERE id=%s
        '''
        params = (nombre, descripcion, categoria_id,
                  precio_costo, precio_venta, stock,
                  stock_minimo, unidad, producto_id)
        db.execute_query(query, params)

    def descontar_stock(self, producto_id, cantidad):
        """Descuenta stock al realizar una venta"""
        query = '''
            UPDATE productos
            SET stock = stock - %s
            WHERE id = %s AND stock >= %s
        '''
        db.execute_query(query, (cantidad, producto_id, cantidad))

    # ── DELETE (soft delete)
    def eliminar(self, producto_id):
        """Elimina lógicamente (no borra el registro)"""
        query = 'UPDATE productos SET activo = FALSE WHERE id = %s'
        db.execute_query(query, (producto_id,))

producto_model = ProductoModel()