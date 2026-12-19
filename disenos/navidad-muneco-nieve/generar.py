"""
Diseño: Muñeco de nieve sencillo (6 colores, ~6.5 x 9 cm).
Ideal para: camiseta o sudadera de color (rojo, azul, verde, negro), bolsa, cojín.
OJO: el cuerpo es blanco -> en tela blanca casi no se ve. Usa tela de color.

Correr:  python disenos/navidad-muneco-nieve/generar.py
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "herramientas"))

from bordado import Color, Diseno, circulo, relleno, satin, triple  # noqa: E402

CX = 40  # centro horizontal (mm). Eje Y hacia ABAJO.

# Cuerpo: 3 bolas que se tocan un poquito (poco traslape = no se pone duro el bordado)
cabeza = circulo(CX, 22, 9, 40)
medio = circulo(CX, 42, 12.5, 48)
base = circulo(CX, 70, 17, 56)

# Sombrero de copa
ala = [(CX - 10, 12), (CX + 10, 12), (CX + 10, 15), (CX - 10, 15)]
copa = [(CX - 6.5, 1), (CX + 6.5, 1), (CX + 6.5, 12.5), (CX - 6.5, 12.5)]

# Bufanda: franja satin en el cuello + una punta que cuelga
bufanda_a = [(CX - 8, 29.0), (CX, 30.2), (CX + 8, 29.0)]
bufanda_b = [(CX - 8, 32.5), (CX, 33.7), (CX + 8, 32.5)]
punta_a = [(CX + 3.5, 32.5), (CX + 5.5, 42)]
punta_b = [(CX + 7.0, 32.0), (CX + 9.0, 41.5)]

# Nariz de zanahoria (satin que termina en punta)
nariz_a = [(CX, 21.6), (CX + 7, 23.3)]
nariz_b = [(CX, 24.0), (CX + 7, 23.5)]

ojos = [circulo(CX - 3.2, 19, 1.1, 14), circulo(CX + 3.2, 19, 1.1, 14)]
botones = [circulo(CX, y, 1.4, 16) for y in (37, 43, 49)]
boca = [(CX - 4 + i * 2, 26.5 + 0.9 * math.sin(math.pi * i / 4)) for i in range(5)]

# Brazos de rama (puntada triple)
brazo_izq = [(CX - 11.5, 40), (CX - 18, 35.5), (CX - 22, 32)]
dedo_izq = [(CX - 18, 35.5), (CX - 21, 37.5)]
brazo_der = [(CX + 11.5, 40), (CX + 18, 35.5), (CX + 22, 32)]
dedo_der = [(CX + 18, 35.5), (CX + 19.5, 32)]


def copo(x, y, r=3.2):
    """Copo de nieve: 3 líneas cruzadas en un solo recorrido."""
    pts = []
    for k in range(3):
        a = math.pi / 2 + k * math.pi / 3
        p1 = (x + r * math.cos(a), y + r * math.sin(a))
        p2 = (x - r * math.cos(a), y - r * math.sin(a))
        pts += [p1, (x, y), p2, (x, y)]
    return pts


d = Diseno("muneco-nieve")
# Blanco más apretado (0.38 mm) para que no se transparente la tela oscura
d.color(Color("Blanco nieve", "#F4F4F4", "Madeira 1001"),
        relleno("base", base, angulo=45, separacion=0.38),
        relleno("medio", medio, angulo=-45, separacion=0.38),
        relleno("cabeza", cabeza, angulo=45, separacion=0.38))
d.color(Color("Marrón ramas", "#6B3E1E", "Madeira 1059"),
        triple("brazo izq", brazo_izq), triple("dedo izq", dedo_izq),
        triple("brazo der", brazo_der), triple("dedo der", dedo_der))
d.color(Color("Rojo bufanda", "#C8102E", "Madeira 1147"),
        satin("bufanda", bufanda_a, bufanda_b), satin("punta bufanda", punta_a, punta_b))
d.color(Color("Naranja zanahoria", "#F26B1D", "Madeira 1078"),
        satin("nariz", nariz_a, nariz_b))
d.color(Color("Negro", "#111111", "Madeira 1000"),
        relleno("ala sombrero", ala, angulo=0), relleno("copa sombrero", copa, angulo=90),
        *[relleno(f"ojo {i+1}", o, angulo=0, bajo_puntada=False) for i, o in enumerate(ojos)],
        triple("boca", boca, largo=1.5),
        *[relleno(f"botón {i+1}", b, angulo=0, bajo_puntada=False) for i, b in enumerate(botones)])
d.color(Color("Azul hielo", "#7CC4E8", "Madeira 1096"),
        triple("copo 1", copo(CX - 26, 12), largo=1.6),
        triple("copo 2", copo(CX + 25, 14), largo=1.6),
        triple("copo 3", copo(CX + 26, 62), largo=1.6),
        triple("copo 4", copo(CX - 27, 58), largo=1.6))

if __name__ == "__main__":
    info = d.exportar(AQUI, fondo="#1F3A68")  # vista previa sobre tela azul marino
    for k, v in info.items():
        print(f"{k}: {v}")
