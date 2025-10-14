from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QDoubleSpinBox, QScrollArea, QFrame, QFileDialog, QMessageBox, QCheckBox,
    QComboBox
)
from PyQt6.QtCore import Qt
import numpy as np

from logic.conversor_unidades import convertir_frecuencia, convertir_potencia
from logic.modelo_senal import Senal
from logic.calculo_espectro import calcular_espectro_total, potencia_ruido_dbm
from logic.graficador import Graficador


# Conversión de ejemplo (puedes eliminar si no usas directamente aquí)
# fc_hz = convertir_frecuencia(valor_fc, unidad_fc, "Hz")
# pot_dbm = convertir_potencia(valor_pot, unidad_pot, "dBm")


class FormularioSenal(QWidget):
    """Widget para ingresar los datos de una señal"""

    def __init__(self, indice, eliminar_callback):
        super().__init__()
        self.indice = indice
        self.eliminar_callback = eliminar_callback
        self._crear_ui()

    def _crear_ui(self):
        layout = QHBoxLayout(self)

        # Frecuencia central
        self.spin_frecuencia = QDoubleSpinBox()
        self.spin_frecuencia.setPrefix("Fc: ")
        self.spin_frecuencia.setRange(0.001, 100000.0)
        self.spin_frecuencia.setValue(2400)
        self.spin_frecuencia.setDecimals(2)
        self.combo_frec = QComboBox()
        self.combo_frec.addItems(["GHz", "MHz", "KHz", "Hz", "mHz", "µHz", "nHz"])
        self.combo_frec.setCurrentText("MHz")

        # Ancho de banda
        self.spin_ancho = QDoubleSpinBox()
        self.spin_ancho.setPrefix("BW: ")
        self.spin_ancho.setRange(0.0001, 10000.0)
        self.spin_ancho.setValue(1.0)
        self.spin_ancho.setDecimals(2)
        self.combo_bw = QComboBox()
        self.combo_bw.addItems(["GHz", "MHz", "KHz", "Hz", "mHz", "µHz", "nHz"])
        self.combo_bw.setCurrentText("MHz")

        # Potencia
        self.spin_potencia = QDoubleSpinBox()
        self.spin_potencia.setPrefix("P: ")
        self.spin_potencia.setRange(-10000, 10000)
        self.spin_potencia.setValue(50)
        self.spin_potencia.setDecimals(2)
        self.combo_pot = QComboBox()
        self.combo_pot.addItems(["dBm", "dBW", "GW", "MW", "kW", "W", "mW", "µW", "nW"])
        self.combo_pot.setCurrentText("dBm")

        btn_eliminar = QPushButton("Eliminar")
        btn_eliminar.clicked.connect(self._eliminar)

        layout.addWidget(QLabel(f"Señal {self.indice + 1}"))
        layout.addWidget(self.spin_frecuencia)
        layout.addWidget(self.combo_frec)
        layout.addWidget(self.spin_ancho)
        layout.addWidget(self.combo_bw)
        layout.addWidget(self.spin_potencia)
        layout.addWidget(self.combo_pot)
        layout.addWidget(btn_eliminar)

    def obtener_senal(self):
    
        valor_fc = self.spin_frecuencia.value()
        valor_bw = self.spin_ancho.value()
        valor_pot = self.spin_potencia.value()

        unidad_fc = self.combo_frec.currentText()
        unidad_bw = self.combo_bw.currentText()
        unidad_pot = self.combo_pot.currentText()

        fc_hz = convertir_frecuencia(valor_fc, unidad_fc, "Hz")
        bw_hz = convertir_frecuencia(valor_bw, unidad_bw, "Hz")
        pot_dbm = convertir_potencia(valor_pot, unidad_pot, "dBm")

        return Senal(
            potencia_dbm=pot_dbm,
            ancho_hz=bw_hz,
            frecuencia_hz=fc_hz
        )

    def _eliminar(self):
        self.eliminar_callback(self)


class VentanaPrincipal(QWidget):
    """Ventana principal con lista dinámica de señales"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simulador de Espectro — Redes Inalámbricas")
        self.setMinimumSize(900, 600)
        self.senales_widgets = []
        self._crear_ui()

    def _crear_ui(self):
        layout_principal = QVBoxLayout(self)

        # Área de señales
        area_scroll = QScrollArea()
        area_scroll.setWidgetResizable(True)
        self.contenedor_senales = QFrame()
        self.layout_senales = QVBoxLayout(self.contenedor_senales)
        area_scroll.setWidget(self.contenedor_senales)

        # --- Parámetros de ruido ---
        contenedor_ruido = QHBoxLayout()

        self.spin_temp = QDoubleSpinBox()
        self.spin_temp.setPrefix("Temperatura: ")
        self.spin_temp.setSuffix(" K")
        self.spin_temp.setRange(0.0, 1000.0)
        self.spin_temp.setDecimals(1)
        self.spin_temp.setSingleStep(1.0)
        self.spin_temp.setSpecialValueText("Auto (300 K)")
        self.spin_temp.setValue(0.0)
        self.spin_temp.setToolTip("Ponga 0 para usar temperatura por defecto (300 K).")

        self.spin_bw_ruido = QDoubleSpinBox()
        self.spin_bw_ruido.setPrefix("BW ruido: ")
        self.spin_bw_ruido.setSuffix(" Hz")
        self.spin_bw_ruido.setRange(0.0, 100e6)
        self.spin_bw_ruido.setDecimals(0)
        self.spin_bw_ruido.setSingleStep(1e3)
        self.spin_bw_ruido.setSpecialValueText("Auto (1 MHz)")
        self.spin_bw_ruido.setValue(0.0)
        self.spin_bw_ruido.setToolTip(
            "Ponga 0 para usar BW por defecto (1 MHz) y piso de ruido -110 dBm."
        )

        contenedor_ruido.addWidget(self.spin_temp)
        contenedor_ruido.addWidget(self.spin_bw_ruido)
        layout_principal.addLayout(contenedor_ruido)

        # Botones
        contenedor_botones = QHBoxLayout()
        btn_agregar = QPushButton("Añadir señal")
        btn_calcular = QPushButton("Calcular espectro")
        btn_exportar = QPushButton("Exportar gráfico")

        self.chk_individuales = QCheckBox("Mostrar señales individuales")
        self.chk_individuales.setChecked(True)
        contenedor_botones.addWidget(self.chk_individuales)

        btn_agregar.clicked.connect(self.agregar_senal)
        btn_calcular.clicked.connect(self.calcular_espectro)
        btn_exportar.clicked.connect(self.exportar_grafico)

        contenedor_botones.addWidget(btn_agregar)
        contenedor_botones.addWidget(btn_calcular)
        contenedor_botones.addWidget(btn_exportar)

        self.graficador = Graficador()

        layout_principal.addWidget(area_scroll)
        layout_principal.addLayout(contenedor_botones)
        layout_principal.addWidget(self.graficador)
        self.agregar_senal()

    def agregar_senal(self):
        indice = len(self.senales_widgets)
        widget = FormularioSenal(indice, self.eliminar_senal)
        self.layout_senales.addWidget(widget)
        self.senales_widgets.append(widget)

    def eliminar_senal(self, widget):
        self.layout_senales.removeWidget(widget)
        widget.deleteLater()
        self.senales_widgets.remove(widget)

    def calcular_espectro(self):
        if not self.senales_widgets:
            QMessageBox.warning(self, "Advertencia", "Agrega al menos una señal.")
            return

        senales = [w.obtener_senal().como_diccionario() for w in self.senales_widgets]

        f_min = min(s["Fc_Hz"] - 5 * s["BW_Hz"] for s in senales)
        f_max = max(s["Fc_Hz"] + 5 * s["BW_Hz"] for s in senales)
        frecs = np.linspace(f_min, f_max, 8000)

        temperatura_usuario = self.spin_temp.value()
        bw_ruido_usuario = self.spin_bw_ruido.value()

        if temperatura_usuario <= 0.0 or bw_ruido_usuario <= 0.0:
            temperatura = 300.0
            bw_ruido = 1e6
            nivel_ruido_dbm = -110.0
        else:
            temperatura = float(temperatura_usuario)
            bw_ruido = float(bw_ruido_usuario)
            nivel_ruido_dbm = potencia_ruido_dbm(bw_ruido, temperatura)

        mostrar_ind = self.chk_individuales.isChecked()

        if mostrar_ind:
            espectro_total_dbm, individuales_dbm = calcular_espectro_total(
                senales, frecs, temperatura=temperatura, devolver_individuales=True
            )
        else:
            espectro_total_dbm = calcular_espectro_total(
                senales, frecs, temperatura=temperatura
            )
            individuales_dbm = None

        etiquetas = [
            f"Señal {i+1} — Fc={s['Fc_Hz']/1e6:.3f} MHz, BW={s['BW_Hz']/1e6:.2f} MHz"
            for i, s in enumerate(senales)
        ]

        self.graficador.graficar_espectro(
            frecs,
            espectro_total_dbm,
            nivel_ruido=nivel_ruido_dbm,
            individuales_dbm=individuales_dbm,
            etiquetas_individuales=etiquetas,
        )

    def exportar_grafico(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar gráfico", "", "PNG (*.png);;JPEG (*.jpg);;PDF (*.pdf)"
        )
        if ruta:
            self.graficador.figura.savefig(ruta)
            QMessageBox.information(self, "Éxito", f"Gráfico guardado en:\n{ruta}")

