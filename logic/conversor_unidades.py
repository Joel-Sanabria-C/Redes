import math

# ==========================
# CONVERSIÓN DE FRECUENCIA
# ==========================
def convertir_frecuencia(valor, unidad_origen, unidad_destino="MHz"):
    """
    Convierte una frecuencia a la unidad deseada.
    Soporta: GHz, MHz, kHz, Hz, mHz, µHz, nHz
    """
    factores = {
        "GHz": 1e9,
        "MHz": 1e6,
        "kHz": 1e3,
        "Hz": 1,
        "mHz": 1e-3,
        "µHz": 1e-6,
        "nHz": 1e-9,
    }

    if unidad_origen not in factores or unidad_destino not in factores:
        raise ValueError(f"Unidad no reconocida ({unidad_origen} o {unidad_destino})")

    # Convertir a Hz, luego a destino
    valor_hz = valor * factores[unidad_origen]
    valor_destino = valor_hz / factores[unidad_destino]
    return valor_destino


# ==========================
# CONVERSIÓN DE POTENCIA
# ==========================
def convertir_potencia(valor, unidad_origen, unidad_destino="dBm"):
    """
    Convierte entre unidades de potencia:
    Soporta: dBm, dBW, GW, MW, kW, W, mW, µW, nW
    Internamente convierte todo a vatios (W) y luego a destino.
    """
    factores_watt = {
        "GW": 1e9,
        "MW": 1e6,
        "kW": 1e3,
        "W": 1,
        "mW": 1e-3,
        "µW": 1e-6,
        "nW": 1e-9,
    }

    # ---- Convertir origen a vatios ----
    if unidad_origen in factores_watt:
        p_w = float(valor) * factores_watt[unidad_origen]
    elif unidad_origen == "dBm":
        p_w = 10 ** ((float(valor) - 30) / 10)
    elif unidad_origen == "dBW":
        p_w = 10 ** (float(valor) / 10)
    else:
        raise ValueError(f"Unidad de potencia no reconocida: {unidad_origen}")

    # ---- Convertir vatios a destino ----
    if unidad_destino in factores_watt:
        return p_w / factores_watt[unidad_destino]
    elif unidad_destino == "dBm":
        p_w = max(p_w, 1e-30)
        return 10 * math.log10(p_w) + 30
    elif unidad_destino == "dBW":
        p_w = max(p_w, 1e-30)
        return 10 * math.log10(p_w)
    else:
        raise ValueError(f"Unidad de destino no reconocida: {unidad_destino}")


# ==========================
# FUNCIONES DE USO RÁPIDO
# ==========================
def a_mhz(valor, unidad_origen):
    """Convierte cualquier unidad a MHz."""
    return convertir_frecuencia(valor, unidad_origen, "MHz")

def a_dbm(valor, unidad_origen):
    """Convierte cualquier unidad de potencia a dBm."""
    return convertir_potencia(valor, unidad_origen, "dBm")
