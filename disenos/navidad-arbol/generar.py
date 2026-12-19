"""
Diseño: Árbol de Navidad sencillo (4 colores, ~6.5 x 8.5 cm).
Ideal para: camiseta, gorra (frente), bolsa de tela, cojín.

Correr:  python disenos/navidad-arbol/generar.py
Salen:   arbol-navidad.dst (para Wilcom/Happy), .pes, .png (vista previa) y la ficha.
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "herramientas"))

from bordado import Color, Diseno, circulo, estrella, relleno, satin  # noqa: E402

# Coordenadas en mm. El eje Y crece hacia ABAJO (como en una hoja de papel).
CX = 32.5

# Pino de 3 pisos (un solo polígono en zigzag)
pino = [
    (CX, 12),                      # punta
    (CX + 13, 30), (CX + 7, 30),   # piso 1
    (CX + 22, 50), (CX + 13, 50),  # piso 2
    (CX + 30, 74),                 # base derecha
    (CX - 30, 74),                 # base izquierda
    (CX - 13, 50), (CX - 22, 50),
    (CX - 7, 30), (CX - 13, 30),
]
tronco = [(CX - 6, 72), (CX + 6, 72), (CX + 6, 85), (CX - 6, 85)]
estrella_top = estrella(CX, 10, 8.5, 3.6)
bolas = [(CX - 4, 27), (CX + 8, 44), (CX - 10, 47), (CX + 3, 60), (CX - 16, 67), (CX + 18, 67)]

# Guirnalda: columna satin en diagonal sobre el pino
riel_a = [(CX - 13, 42.0), (CX + 8, 34.5)]
riel_b = [(CX - 13, 44.5), (CX + 8, 37.0)]
riel_c = [(CX - 19, 63.0), (CX + 15, 56.0)]
riel_d = [(CX - 19, 65.5), (CX + 15, 58.5)]

d = Diseno("arbol-navidad")
d.color(Color("Marrón tronco", "#6B3E1E", "Madeira 1059"),
        relleno("tronco", tronco, angulo=90))
d.color(Color("Verde pino", "#1B7F3B", "Madeira 1051"),
        relleno("pino", pino, angulo=35))
d.color(Color("Dorado guirnalda", "#D9A400", "Madeira 1025"),
        satin("guirnalda 1", riel_a, riel_b), satin("guirnalda 2", riel_c, riel_d))
d.color(Color("Rojo bolas", "#C8102E", "Madeira 1147"),
        *[relleno(f"bola {i+1}", circulo(x, y, 2.6, 24), angulo=0, separacion=0.45,
                  bajo_puntada=False) for i, (x, y) in enumerate(bolas)])
d.color(Color("Amarillo estrella", "#FFD200", "Madeira 1023"),
        relleno("estrella", estrella_top, angulo=90))

if __name__ == "__main__":
    info = d.exportar(AQUI)
    for k, v in info.items():
        print(f"{k}: {v}")
