# config.py
# Configuración de la base de datos
# NUNCA subas este archivo a Git con datos reales

import os
from dotenv import load_dotenv

load_dotenv()  # Carga variables del archivo .env

# ── MySQL 
MYSQL_CONFIG = {
    'host':     os.getenv('DB_HOST',     'localhost'),
    'port':     int(os.getenv('DB_PORT', '3306')),
    'user':     os.getenv('DB_USER',     'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME',     'inventario_db'),
    'charset':  'utf8mb4',
    'autocommit': False,
}

APP_CONFIG = {
    'title':    'Sistema de Inventario y Ventas',
    'version':  '1.0.0',
    'theme':    'dark',   # 'dark' o 'light'
    'color':    'green',  # Colores: blue, green, dark-blue
}
