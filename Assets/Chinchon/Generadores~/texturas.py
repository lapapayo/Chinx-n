"""Texturas tileables (tapete, madera, tela) generadas con ruido periódico (FFT)."""
import sys, os
import numpy as np
from PIL import Image

OUT = sys.argv[1]
N = 1024
rng = np.random.default_rng(7)


def ruido(freq_max, n=N, aniso=1.0):
    """Ruido periódico suave: filtra ruido blanco en frecuencia (siempre tilea).
    aniso > 1 estira el ruido a lo largo de X (vetas)."""
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    r = np.sqrt((fx * aniso) ** 2 + fy ** 2)
    spec = np.fft.fft2(rng.standard_normal((n, n))) * np.exp(-(r / freq_max) ** 2)
    out = np.real(np.fft.ifft2(spec))
    return (out - out.mean()) / (out.std() + 1e-9)


def guardar(arr, name):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + ".png"), optimize=True)


os.makedirs(OUT, exist_ok=True)

# Tapete: verde de fieltro con grano fino y manchas suaves
base = np.array([28, 92, 52], float)
v = 1 + 0.06 * ruido(400) + 0.05 * ruido(25) + 0.03 * ruido(6)
guardar(base[None, None, :] * v[..., None], "Tapete")

# Madera: vetas finas a lo largo de X, poco deformadas
y = np.arange(N)[:, None] / N
warp = 0.010 * ruido(4, aniso=3) + 0.002 * ruido(20, aniso=4)
vetas = 0.5 + 0.5 * np.sin(2 * np.pi * (36 * y + warp * 36))
vetas = vetas ** 2.2
fibra = 0.06 * ruido(250, aniso=12) + 0.05 * ruido(40, aniso=6)
claro, oscuro = np.array([168, 108, 62], float), np.array([118, 70, 38], float)
t = np.clip(0.75 - 0.6 * vetas + fibra, 0, 1)[..., None]
guardar(oscuro * (1 - t) + claro * t, "Madera")

# Tela del asiento: rojo oscuro con trama
xx, yy = np.meshgrid(np.arange(N), np.arange(N))
trama = 0.5 + 0.25 * np.sin(2 * np.pi * xx / 8) * np.sin(2 * np.pi * yy / 8)
v = 0.85 + 0.15 * trama + 0.04 * ruido(200)
guardar(np.array([120, 24, 30], float)[None, None, :] * v[..., None], "Tela")
print("ok")
