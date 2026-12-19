"""
Motor de bordado sencillo (basado en pyembroidery).

Convierte figuras (polígonos, círculos, líneas) en puntadas reales y exporta:
  - .DST  -> lo lee la máquina HAPPY y lo abre WILCOM (ahí se guarda como .EMB)
  - .PES  -> por si alguna vez usas una máquina Brother
  - .PNG  -> vista previa para ver cómo queda
  - ficha -> hoja de producción (colores, puntadas, tamaño, tiempo)

Unidades: todo se escribe en MILÍMETROS (mm). Internamente pyembroidery usa
décimas de milímetro, la conversión la hace este archivo.

Tipos de puntada que sabe hacer:
  - relleno (tatami): llena áreas grandes, como el pino del árbol.
  - satin (columna/raso): borde brillante, para letras y contornos gruesos.
  - corrido (running): línea simple, para detalles finos y bajo-puntada.
  - triple: línea que pasa 3 veces, más gruesa y visible.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import pyembroidery as pe

MM = 10  # 1 mm = 10 unidades de pyembroidery


# ---------------------------------------------------------------- geometría
def rotar(p, ang, centro=(0.0, 0.0)):
    c, s = math.cos(ang), math.sin(ang)
    x, y = p[0] - centro[0], p[1] - centro[1]
    return (x * c - y * s + centro[0], x * s + y * c + centro[1])


def circulo(cx, cy, r, lados=48):
    return [(cx + r * math.cos(2 * math.pi * i / lados),
             cy + r * math.sin(2 * math.pi * i / lados)) for i in range(lados)]


def estrella(cx, cy, r_ext, r_int, puntas=5, giro=-math.pi / 2):
    pts = []
    for i in range(puntas * 2):
        r = r_ext if i % 2 == 0 else r_int
        a = giro + math.pi * i / puntas
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _anillos(poligono):
    """Acepta una figura simple [(x,y),...] o una lista de anillos [[...], [hueco], ...]."""
    if poligono and isinstance(poligono[0][0], (int, float)):
        return [poligono]
    return poligono


def _cruces_fila(poligono, y):
    xs = []
    for anillo in _anillos(poligono):
        n = len(anillo)
        for i in range(n):
            (x1, y1), (x2, y2) = anillo[i], anillo[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def _adentro(poligono, p):
    x, y = p
    dentro = False
    for anillo in _anillos(poligono):
        n = len(anillo)
        for i in range(n):
            (x1, y1), (x2, y2) = anillo[i], anillo[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                dentro = not dentro
    return dentro


def _camino_adentro(poligono, a, b, muestras=8, margen=0.35):
    """¿La recta a->b queda dentro de la figura? (se prueba un poco hacia adentro)"""
    for i in range(1, muestras):
        t = i / muestras
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if not _adentro(poligono, p):
            return False
    return True


def _encoger(poligono, d):
    """Achica el polígono 'd' mm hacia el centro (aprox. para la bajo-puntada)."""
    cx = sum(p[0] for p in poligono) / len(poligono)
    cy = sum(p[1] for p in poligono) / len(poligono)
    out = []
    for x, y in poligono:
        dx, dy = x - cx, y - cy
        L = math.hypot(dx, dy) or 1
        k = max(L - d, L * 0.5) / L
        out.append((cx + dx * k, cy + dy * k))
    return out


def _dividir(a, b, largo):
    """Puntos intermedios de a->b con puntadas de 'largo' mm como máximo."""
    L = math.dist(a, b)
    n = max(1, math.ceil(L / largo))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]


# ---------------------------------------------------------------- objetos
@dataclass
class Objeto:
    nombre: str
    puntadas: list = field(default_factory=list)  # lista de bloques; cada bloque = lista de (x,y)


def corrido(nombre, camino, largo=2.5, cerrado=False):
    pts = list(camino) + ([camino[0]] if cerrado else [])
    limpios = [pts[0]]
    for q in pts[1:]:  # quita puntos repetidos (darían puntadas de < 0.3 mm que rompen hilo)
        if math.dist(q, limpios[-1]) >= 0.3:
            limpios.append(q)
    pts = limpios
    salida = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        salida += _dividir(a, b, largo)
    return Objeto(nombre, [salida])


def triple(nombre, camino, largo=2.0):
    """Puntada triple: la línea va, vuelve y va otra vez. Se ve gruesa (brazos, copos, tallos)."""
    camino = list(camino)
    ida = corrido(nombre, camino, largo).puntadas[0]
    vuelta = corrido(nombre, camino[::-1], largo).puntadas[0]
    return Objeto(nombre, [ida + vuelta[1:] + ida[1:]])


def relleno(nombre, poligono, angulo=45, separacion=0.42, largo=3.5,
            bajo_puntada=True, compensacion=0.2, agujeros=()):
    """Relleno tatami. separacion = distancia entre filas (0.4 mm = densidad normal).
    agujeros = lista de figuras que quedan SIN bordar dentro (ej. el centro de un anillo)."""
    anillos = [list(poligono)] + [list(a) for a in agujeros]
    ang = math.radians(angulo)
    cx = sum(p[0] for p in poligono) / len(poligono)
    cy = sum(p[1] for p in poligono) / len(poligono)
    poly = [[rotar(p, -ang, (cx, cy)) for p in a] for a in anillos]
    ys = [p[1] for p in poly[0]]
    y, ymax = min(ys) + separacion / 2, max(ys)

    # Agrupa los tramos de cada fila en "cadenas" que se pueden coser seguidas
    cadenas = []  # cada cadena: lista de (y, x1, x2)
    abiertas = []
    while y < ymax:
        tramos = _cruces_fila(poly, y)
        nuevas = []
        for t in tramos:
            destino = None
            for c in abiertas:
                _, a, b = c[-1]
                if t[0] < b and t[1] > a and c not in [n for n in nuevas]:
                    destino = c
                    break
            if destino is None:
                destino = []
                cadenas.append(destino)
            destino.append((y, t[0] - compensacion, t[1] + compensacion))
            nuevas.append(destino)
        abiertas = nuevas
        y += separacion

    bloques = []
    if bajo_puntada and not agujeros:  # contorno interior para que la tela no se arrugue
        bajo = _encoger(poligono, 0.6)
        bloques.append(corrido(nombre, bajo, largo=2.5, cerrado=True).puntadas[0])
    elif bajo_puntada:  # figura con huecos: bajo-puntada en rejilla, cruzada al relleno
        rejilla = relleno(nombre, poligono, angulo=angulo + 90, separacion=2.0, largo=4.0,
                          bajo_puntada=False, compensacion=-0.6, agujeros=agujeros)
        bloques += rejilla.puntadas

    for c in cadenas:
        pts = []
        for i, (yy, a, b) in enumerate(c):
            ida = (a, yy), (b, yy)
            if i % 2:
                ida = ida[::-1]
            # Si la fila siguiente empieza lejos (escalón de la figura), no cruzamos
            # por fuera: cerramos este bloque y la máquina corta y salta.
            if pts and math.dist(pts[-1], ida[0]) > max(1.5, separacion * 3):
                if _camino_adentro(poly, pts[-1], ida[0]):
                    pts += _dividir(pts[-1], ida[0], largo)[:-1]  # bordea por dentro, sin cortar
                else:
                    bloques.append([rotar(p, ang, (cx, cy)) for p in pts])
                    pts = []
            # desfase para que las puntadas no queden alineadas (efecto "ladrillo")
            fase = (i % 3) * largo / 3
            ini, fin = ida
            pts.append(ini)
            L = abs(fin[0] - ini[0])
            sentido = 1 if fin[0] > ini[0] else -1
            x = ini[0] + sentido * (fase if fase > 0.5 else largo)
            while (fin[0] - x) * sentido > 0.6:
                pts.append((x, yy))
                x += sentido * largo
            pts.append(fin)
            _ = L
        bloques.append([rotar(p, ang, (cx, cy)) for p in pts])
    # limpia puntadas de < 0.3 mm (salen en las puntas muy finas de una figura)
    limpios = []
    for b in bloques:
        nb = [b[0]] if b else []
        for q in b[1:]:
            if math.dist(q, nb[-1]) >= 0.3:
                nb.append(q)
        limpios.append(nb)
    return Objeto(nombre, limpios)


def satin(nombre, lado_a, lado_b, densidad=0.4):
    """Columna satin entre dos rieles (listas de puntos con la misma cantidad)."""
    pts = []
    pasos = []
    for (a1, a2), (b1, b2) in zip(zip(lado_a, lado_a[1:]), zip(lado_b, lado_b[1:])):
        L = max(math.dist(a1, a2), math.dist(b1, b2))
        n = max(1, math.ceil(L / densidad))
        for i in range(n):
            t = i / n
            pasos.append(((a1[0] + (a2[0] - a1[0]) * t, a1[1] + (a2[1] - a1[1]) * t),
                          (b1[0] + (b2[0] - b1[0]) * t, b1[1] + (b2[1] - b1[1]) * t)))
    for i, (a, b) in enumerate(pasos):
        pts += [a, b] if i % 2 == 0 else [b, a]
    return Objeto(nombre, [pts])


def _amarre(p, hacia, d=0.5):
    """Dos puntaditas de ida y vuelta desde p en dirección a 'hacia'."""
    L = math.dist(p, hacia)
    if L < 1e-6:
        return [p]
    q = (p[0] + (hacia[0] - p[0]) * d / L, p[1] + (hacia[1] - p[1]) * d / L)
    return [q, p, q, p]


# ---------------------------------------------------------------- diseño
@dataclass
class Color:
    nombre: str
    hex: str            # color de pantalla, ej "#1B7F3B"
    referencia: str = ""  # referencia de hilo (Madeira, Isacord...) si la sabes


class Diseno:
    def __init__(self, nombre):
        self.nombre = nombre
        self.capas: list[tuple[Color, list[Objeto]]] = []

    def color(self, color: Color, *objetos: Objeto):
        self.capas.append((color, list(objetos)))
        return self

    # ---- construcción del archivo
    def _patron(self):
        pat = pe.EmbPattern()
        ultimo = None
        for idx, (color, objetos) in enumerate(self.capas):
            hilo = pe.EmbThread()
            hilo.set_hex_color(color.hex)
            hilo.description = color.nombre
            hilo.catalog_number = color.referencia
            pat.add_thread(hilo)
            if idx > 0:
                pat.add_command(pe.COLOR_CHANGE)
            for obj in objetos:
                for bloque in obj.puntadas:
                    if not bloque:
                        continue
                    x0, y0 = bloque[0]
                    if ultimo is not None and math.dist(ultimo, (x0, y0)) > 3:
                        pat.add_command(pe.TRIM)
                    pat.add_stitch_absolute(pe.JUMP, x0 * MM, y0 * MM)
                    # puntadas de amarre (para que el hilo no se suelte), hacia DENTRO
                    # de la figura: van en la misma dirección de la costura.
                    for x, y in _amarre(bloque[0], bloque[1] if len(bloque) > 1 else bloque[0]):
                        pat.add_stitch_absolute(pe.STITCH, x * MM, y * MM)
                    for x, y in bloque[1:]:
                        pat.add_stitch_absolute(pe.STITCH, x * MM, y * MM)
                    xf, yf = bloque[-1]
                    for x, y in _amarre(bloque[-1], bloque[-2] if len(bloque) > 1 else bloque[-1]):
                        pat.add_stitch_absolute(pe.STITCH, x * MM, y * MM)
                    ultimo = (xf, yf)
            pat.add_command(pe.TRIM)
            ultimo = None
        pat.add_command(pe.END)
        # centrar el diseño en (0,0): la máquina Happy arranca desde el centro del bastidor
        x1, y1, x2, y2 = pat.bounds()
        pat.translate(-(x1 + x2) / 2, -(y1 + y2) / 2)
        return pat

    def revisar(self, pat=None):
        """Revisión automática: avisa de puntadas muy largas/cortas y del tamaño."""
        pat = pat or self._patron()
        largas = cortas = 0
        prev = None
        for x, y, cmd in pat.stitches:
            if cmd == pe.STITCH and prev is not None:
                d = math.dist(prev, (x, y)) / MM
                if d > 7.0:
                    largas += 1
                if 0 < d < 0.3:
                    cortas += 1
            prev = (x, y) if cmd in (pe.STITCH, pe.JUMP) else prev
        x1, y1, x2, y2 = pat.bounds()
        return {
            "ancho_mm": round((x2 - x1) / MM, 1),
            "alto_mm": round((y2 - y1) / MM, 1),
            "puntadas": pat.count_stitches(),
            "colores": len(self.capas),
            "puntadas_muy_largas(>7mm)": largas,
            "puntadas_muy_cortas(<0.3mm)": cortas,
        }

    def exportar(self, carpeta, base=None, fondo="#FFFFFF"):
        """fondo = color de la tela para la vista previa (ej. "#1F3A68" azul marino)."""
        import os
        base = base or self.nombre
        os.makedirs(carpeta, exist_ok=True)
        pat = self._patron()
        ruta = lambda ext: os.path.join(carpeta, f"{base}.{ext}")
        pe.write_dst(pat, ruta("dst"), {"extended_header": True})
        pe.write_pes(pat, ruta("pes"))
        pe.write_png(pat, ruta("png"), {"background": fondo, "linewidth": 3})
        info = self.revisar(pat)
        minutos = info["puntadas"] / 650  # Happy a ~650 ppm (puntadas por minuto) aprox.
        with open(ruta("ficha.txt"), "w", encoding="utf-8") as f:
            f.write(f"FICHA DE PRODUCCIÓN — {self.nombre}\n{'=' * 50}\n")
            f.write(f"Tamaño: {info['ancho_mm']} mm de ancho x {info['alto_mm']} mm de alto\n")
            f.write(f"Puntadas totales: {info['puntadas']}\n")
            f.write(f"Tiempo aprox. en máquina: {minutos:.0f} min (+ cambios de color)\n")
            f.write(f"Cambios de color: {info['colores']}\n\nORDEN DE COLORES (aguja):\n")
            for i, (c, objs) in enumerate(self.capas, 1):
                ref = f" — hilo {c.referencia}" if c.referencia else ""
                f.write(f"  {i}. {c.nombre} ({c.hex}){ref}: {', '.join(o.nombre for o in objs)}\n")
            f.write("\nREVISIÓN AUTOMÁTICA:\n")
            f.write(f"  Puntadas muy largas (>7 mm): {info['puntadas_muy_largas(>7mm)']}\n")
            f.write(f"  Puntadas muy cortas (<0.3 mm): {info['puntadas_muy_cortas(<0.3mm)']}\n")
            f.write("\nCÓMO PASARLO A .EMB:\n  Wilcom > Archivo > Abrir > este .dst > Archivo > Guardar como > tipo EMB\n")
        return info
