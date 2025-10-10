import numpy as np

# --- Constantes físicas ---
K_BOLTZMANN = 1.380649e-23  # Constante de Boltzmann (J/K)

# --- Conversión de unidades ---
def dbm_a_watios(dbm: float) -> float:
    """Convierte dBm a vatios"""
    return 10 ** ((dbm - 30) / 10)

def watios_a_dbm(watios: float) -> float:
    """Convierte vatios a dBm"""
    watios = np.maximum(watios, 1e-30)  # evitar log(0)
    return 10 * np.log10(watios) + 30


# --- Modelo de señal ---
def espectro_gaussiano(frecuencias: np.ndarray, fc: float, ancho_hz: float, potencia_w: float) -> np.ndarray:
    """
    Genera una forma espectral gaussiana con ancho de banda aproximado BW
    y potencia total igual a 'potencia_w'
    """
    sigma = ancho_hz / (2 * np.sqrt(2 * np.log(2)))  # relación entre BW y sigma
    g = np.exp(-0.5 * ((frecuencias - fc) / sigma) ** 2)

    paso_frec = frecuencias[1] - frecuencias[0]
    integral = np.sum(g) * paso_frec
    if integral == 0:
        return np.zeros_like(frecuencias)
    return g * (potencia_w / integral)


# --- Ruido térmico ---
def potencia_ruido_dbm(ancho_hz: float = None, temperatura_k: float = None) -> float:
    """
    Calcula el piso de ruido térmico total en dBm.
    Si no se especifica BW o temperatura, usa -110 dBm y 300 K por defecto.
    """
    if ancho_hz is None or temperatura_k is None:
        return -110.0  # valor por defecto

    p_w = K_BOLTZMANN * temperatura_k * ancho_hz
    return watios_a_dbm(p_w)


def densidad_ruido_w_hz(temperatura_k: float = 300.0) -> float:
    """Devuelve la densidad espectral de ruido (W/Hz)"""
    return K_BOLTZMANN * temperatura_k


# --- Espectro total (ahora puede devolver individuales) ---
def calcular_espectro_total(senales: list, frecuencias: np.ndarray, temperatura: float = 300.0, devolver_individuales: bool = False):
    """
    Calcula el espectro combinado de varias señales y ruido térmico.
    - senales: lista de diccionarios {"Pot_dBm","BW_Hz","Fc_Hz"}
    - frecuencias: vector de frecuencias en Hz
    - temperatura: en K
    - devolver_individuales: si True devuelve (espectro_total_dbm, [espec_ind_dbm,...])
    """
    paso_frec = frecuencias[1] - frecuencias[0]
    ruido_w = densidad_ruido_w_hz(temperatura) * paso_frec
    espectro_total_w = np.ones_like(frecuencias) * ruido_w

    lista_individual_w = []
    for s in senales:
        potencia_w = dbm_a_watios(s["Pot_dBm"])
        espec_w = espectro_gaussiano(frecuencias, s["Fc_Hz"], s["BW_Hz"], potencia_w)
        lista_individual_w.append(espec_w)
        espectro_total_w += espec_w

    espectro_total_dbm = watios_a_dbm(espectro_total_w)

    if devolver_individuales:
        lista_individual_dbm = [watios_a_dbm(e) for e in lista_individual_w]
        return espectro_total_dbm, lista_individual_dbm

    return espectro_total_dbm
