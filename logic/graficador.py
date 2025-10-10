from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class Graficador(FigureCanvas):
    """Widget de Matplotlib integrado en PyQt6"""

    def __init__(self, padre=None):
        self.figura = Figure(figsize=(7, 4), tight_layout=True)
        super().__init__(self.figura)
        self.ejes = self.figura.add_subplot(111)
        self.ejes.set_xlabel("Frecuencia (MHz)")
        self.ejes.set_ylabel("Nivel (dBm)")
        self.ejes.grid(True)

    def graficar_espectro(self, frecuencias, espectro_total_dbm, nivel_ruido=None, individuales_dbm=None, etiquetas_individuales=None):
        """
        - frecuencias: numpy array en Hz
        - espectro_total_dbm: array en dBm
        - nivel_ruido: valor en dBm para dibujar línea de ruido (opcional)
        - individuales_dbm: lista de arrays (cada uno en dBm) o None
        - etiquetas_individuales: lista de strings para la leyenda de individuales
        """
        self.ejes.clear()

        # Graficar individuales (si existen)
        if individuales_dbm is not None:
            for i, espec_dbm in enumerate(individuales_dbm):
                etiqueta = None
                if etiquetas_individuales and i < len(etiquetas_individuales):
                    etiqueta = etiquetas_individuales[i]
                else:
                    etiqueta = f"Señal {i+1}"
                # línea punteada para cada señal
                self.ejes.plot(frecuencias / 1e6, espec_dbm, linestyle='--', linewidth=1.0, label=etiqueta)

        # Graficar total (sobre las individuales)
        self.ejes.plot(frecuencias / 1e6, espectro_total_dbm, color="tab:blue", linewidth=1.6, label="Espectro total")

        # Piso de ruido
        if nivel_ruido is not None:
            self.ejes.axhline(nivel_ruido, color="gray", linestyle="--", label=f"Piso de ruido ({nivel_ruido:.1f} dBm)")

        self.ejes.set_xlabel("Frecuencia (MHz)")
        self.ejes.set_ylabel("Nivel (dBm)")
        self.ejes.legend()
        self.ejes.grid(True)
        self.draw()
