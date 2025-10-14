import sys
from PyQt6.QtWidgets import QApplication
from ui.ui_principal import VentanaPrincipal

def main():
    app = QApplication(sys.argv)
    ventana = VentanaPrincipal()
    ventana.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()



#en la terminal del proyecto inslar PyQt6 con este comando:   pip install PyQt6