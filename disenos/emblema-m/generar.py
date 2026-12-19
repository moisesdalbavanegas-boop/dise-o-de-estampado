"""
Diseño ORIGINAL: Emblema "M" (inicial de Moisés). 2 colores, 9 x 9 cm.
Anillo completo plateado con borde verde, M geométrica al centro y una chispa
de 4 puntas dentro de la "V" de la M. Ideal para pecho de camiseta/sudadera, tela oscura.

Correr:  python disenos/emblema-m/generar.py
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "herramientas"))

from bordado import Color, Diseno, circulo, estrella, relleno, satin, triple  # noqa: E402

C = 45.0          # centro (mm)
R_EXT = 44.0      # borde exterior del anillo
R_INT = 35.0      # borde interior del anillo  -> anillo de 9 mm
BORDE = 1.6       # ancho del satin verde
LADOS = 120       # muchos lados = círculo bien redondo

def aro(r):
    return circulo(C, C, r, LADOS)

def cerrar(pts):
    return pts + [pts[0]]

# M geométrica: palos de 8 mm, diagonales paralelas (todo con el mismo grosor)
M = [(-22, 19), (-22, -19), (-13, -19), (0, -1), (13, -19), (22, -19), (22, 19),
     (14, 19), (14, -5), (3, 10), (-3, 10), (-14, -5), (-14, 19)]
M = [(C + x, C + y) for x, y in M]

chispa = estrella(C, C - 12.5, 4.6, 1.4, puntas=4, giro=-math.pi / 2)

d = Diseno("emblema-m")
d.color(Color("Gris plata", "#A7B4B8", "Madeira 1012 (o metálico plata)"),
        relleno("anillo", aro(R_EXT - 0.6), angulo=0, separacion=0.40,
                agujeros=[aro(R_INT + 0.6)]),
        relleno("M", M, angulo=45, separacion=0.40))
d.color(Color("Verde", "#2FB36A", "Madeira 1049"),
        satin("borde exterior", cerrar(aro(R_EXT)), cerrar(aro(R_EXT - BORDE))),
        satin("borde interior", cerrar(aro(R_INT + BORDE)), cerrar(aro(R_INT))),
        triple("contorno M", cerrar(M), largo=2.0),
        relleno("chispa", chispa, angulo=90, separacion=0.38, bajo_puntada=False))

if __name__ == "__main__":
    info = d.exportar(AQUI, fondo="#000000")
    for k, v in info.items():
        print(f"{k}: {v}")
