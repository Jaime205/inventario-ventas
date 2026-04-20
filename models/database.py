# models/database.py
import mysql.connector
from mysql.connector import Error
from config import MYSQL_CONFIG

class Database:
    """Singleton para gestionar la conexión MySQL"""
    _instance = None
    _connection = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """Establece la conexión con MySQL"""
        try:
            if not self._connection or not self._connection.is_connected():
                self._connection = mysql.connector.connect(**MYSQL_CONFIG)
                print('Conexión MySQL establecida')
        except Error as e:
            print(f'Error al conectar MySQL: {e}')
            raise

    def get_connection(self):
        """Retorna la conexión activa"""
        self.connect()
        return self._connection

    def execute_query(self, query, params=None, fetch=False):
        """Ejecuta un query con manejo de errores"""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            if fetch:
                result = cursor.fetchall()
                return result
            else:
                conn.commit()
                return cursor.lastrowid
        except Error as e:
            conn.rollback()
            print(f'Error en query: {e}')
            raise
        finally:
            cursor.close()

    def close(self):
        if self._connection and self._connection.is_connected():
            self._connection.close()
            print('🔌 Conexión MySQL cerrada')

# Instancia global
db = Database()