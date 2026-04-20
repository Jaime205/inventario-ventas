# main.py
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.database import db
from views.main_window import MainWindow

if __name__ == '__main__':
    try:
        db.connect()  # Verificar conexión al iniciar
        app = MainWindow()
        app.run()
    finally:
        db.close()
