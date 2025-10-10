class Senal:
    """Modelo que representa una señal de radio con sus parámetros"""

    def __init__(self, potencia_dbm=-50, ancho_hz=1e6, frecuencia_hz= 2.4e9):
        self.potencia_dbm = potencia_dbm
        self.ancho_hz = ancho_hz
        self.frecuencia_hz = frecuencia_hz
    
    def como_diccionario(self):
        """Devuelve la señal como diccionario para uso en cálculos"""
        return{
            "Pot_dBm": self.potencia_dbm,
            "BW_Hz": self.ancho_hz,
            "Fc_Hz": self.frecuencia_hz
        }
        
    def __repr__(self):
        return (f"<Señal Fc={self.frecuencia_hz/1e6:.3f} MHz "
                f"BW={self.ancho_hz/1e6:.3f} MHz "
                f"P={self.potencia_dbm:.1f} dBm>")




#Ejemplo de como instanciar la clase:  s1 = Senal(-40, 200e3, 2.4e9) print(s1.como_diccionario())