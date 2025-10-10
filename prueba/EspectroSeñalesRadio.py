#!/usr/bin/env python3
# archivo: espectro_demo.py
import numpy as np
import matplotlib.pyplot as plt

# Constante de Boltzmann
k = 1.380649e-23

def dbm_to_watts(dbm):
    return 10**((dbm - 30)/10)

def watts_to_dbm(w):
    return 10*np.log10(w) + 30

def gaussian_spectrum(freqs, fc, bw_hz, power_w):
    # Gaussian with FWHM ~= bw_hz. sigma = FWHM/(2*sqrt(2*ln2))
    sigma = bw_hz / (2*np.sqrt(2*np.log(2)))
    # unnormalized gaussian
    g = np.exp(-0.5 * ((freqs - fc)/sigma)**2)
    # normalize so integral (sum*df) equals power_w
    df = freqs[1] - freqs[0]
    g_sum = np.sum(g) * df
    if g_sum == 0:
        return np.zeros_like(freqs)
    return g * (power_w / g_sum)

def noise_power_dbm(B_hz, T_k=300.0):
    p_w = k * T_k * B_hz
    return watts_to_dbm(p_w)

# --- Parámetros de ejemplo ---
signals = [
    {"PdBm": -30.0, "BW_Hz": 200e3, "Fc_Hz": 2.4e9},
    {"PdBm": -50.0, "BW_Hz": 100e3, "Fc_Hz": 2.4005e9},
    {"PdBm": -60.0, "BW_Hz": 50e3,  "Fc_Hz": 2.4015e9},
]

# Frecuencia de visualización
fc_min = 2.398e9
fc_max = 2.403e9
N = 20000
freqs = np.linspace(fc_min, fc_max, N)
df = freqs[1] - freqs[0]

# Construir espectro en vatios/Hz integrado por bin
spectrum_watts = np.zeros_like(freqs)

for s in signals:
    p_w = dbm_to_watts(s["PdBm"])
    spec = gaussian_spectrum(freqs, s["Fc_Hz"], s["BW_Hz"], p_w)
    spectrum_watts += spec

# Añadir piso de ruido por bin: p_bin = k*T*df (si quieres densidad por bin)
T = 300.0
noise_per_bin_w = k * T * df
spectrum_watts += noise_per_bin_w  # añade ruido plano

# Convertir a dBm
spectrum_dbm = watts_to_dbm(spectrum_watts)

# Línea de piso de ruido total para una BW típica (p.ej. 1 MHz)
bw_test = 1e6
p_noise_bw_dbm = noise_power_dbm(bw_test, T)

# Plot
plt.figure(figsize=(10,5))
plt.plot((freqs-1e9)/1e6, spectrum_dbm, label='Espectro total (dBm)')
plt.axhline(p_noise_bw_dbm, color='gray', ls='--', label=f'Piso ruido ({bw_test/1e6:.3f} MHz) = {p_noise_bw_dbm:.1f} dBm')
plt.xlabel('Frecuencia (MHz)')
plt.ylabel('Nivel (dBm)')
plt.title('Espectro simulado (suma de señales + ruido)')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
