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
  - plumete(): satín para CUALQUIER figura, con ángulo fijo o radial (aros), y plumete partido
    automático si una puntada pasa de 7 mm.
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


def _densificar(anillo, paso=0.4):
    out = []
    for a, b in zip(anillo, anillo[1:] + anillo[:1]):
        out.append(a)
        out += _dividir(a, b, paso)[:-1]
    return out


# Desfases del tatami (fracción del largo de puntada) que se repiten fila tras fila.
# Este orden 0, 1/2, 1/4, 3/4 reparte los pinchazos sin formar líneas diagonales visibles.
PATRON_TATAMI = (0.0, 0.5, 0.25, 0.75)

# Valores recomendados según la tela (separación de filas, largo de puntada, compensación)
TELAS = {
    "normal":    dict(separacion=0.40, largo=3.5, compensacion=0.20),  # dril, gabardina, algodón
    "camiseta":  dict(separacion=0.45, largo=3.0, compensacion=0.30),  # punto/jersey, se estira
    "gorra":     dict(separacion=0.40, largo=3.0, compensacion=0.25),
    "toalla":    dict(separacion=0.38, largo=3.5, compensacion=0.20),  # usar topping soluble encima
    "fina":      dict(separacion=0.50, largo=3.0, compensacion=0.15),  # seda, popelina
}


def _es_convexo(poligono):
    signo = 0
    n = len(poligono)
    for i in range(n):
        (x1, y1), (x2, y2), (x3, y3) = poligono[i], poligono[(i + 1) % n], poligono[(i + 2) % n]
        z = (x2 - x1) * (y3 - y2) - (y2 - y1) * (x3 - x2)
        if abs(z) > 1e-9:
            if signo and (z > 0) != (signo > 0):
                return False
            signo = z
    return True


def _area(poligono):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2)
                   in zip(poligono, poligono[1:] + poligono[:1]))) / 2


def _filas(poly, separacion, compensacion):
    """Corta la figura en filas horizontales y agrupa los tramos en 'cadenas'
    (zonas que se pueden coser de seguido, ida y vuelta, sin cortar el hilo)."""
    ys = [p[1] for p in poly[0]]
    y, ymax = min(ys) + separacion / 2, max(ys)
    cadenas, abiertas = [], []
    while y < ymax:
        nuevas = []
        usadas = set()
        for a, b in _cruces_fila(poly, y):
            if b - a < 0.3:  # tramo de menos de 0.3 mm: no se puede coser
                continue
            destino = None
            for c in abiertas:
                _, pa, pb = c[-1]
                if a < pb and b > pa and id(c) not in usadas:
                    destino = c
                    break
            if destino is None:
                destino = []
                cadenas.append(destino)
            usadas.add(id(destino))
            destino.append((y, a - compensacion, b + compensacion))
            nuevas.append(destino)
        abiertas = nuevas
        y += separacion
    return cadenas


def _coser_fila(y, ini, fin, largo, desfase, borde_min):
    """Puntos de una fila. Los pinchazos caen en una CUADRÍCULA FIJA
    (múltiplos de 'largo' + desfase de la fila), igual en toda la figura:
    eso es lo que hace que el tatami se vea parejo, como ladrillos bien puestos."""
    sentido = 1 if fin >= ini else -1
    lo, hi = min(ini, fin), max(ini, fin)
    k0 = math.floor((lo - desfase) / largo) + 1
    xs = []
    x = k0 * largo + desfase
    while x < hi:
        if x - lo >= borde_min and hi - x >= borde_min:  # nada de puntaditas en el borde
            xs.append(x)
        x += largo
    if sentido < 0:
        xs.reverse()
    return [(ini, y)] + [(x, y) for x in xs] + [(fin, y)]


def relleno(nombre, poligono, angulo=45, separacion=None, largo=None,
            bajo_puntada=True, compensacion=None, agujeros=(), tela="normal",
            patron=PATRON_TATAMI, borde_min=1.0, centro=None):
    """Relleno TATAMI de calidad.

    - separacion: distancia entre filas (densidad). 0.40 mm normal.
    - largo: largo de cada puntada (3-4 mm).
    - compensacion: cuánto se alarga cada fila para contrarrestar que el hilo "encoge" la figura.
    - tela: "normal", "camiseta", "gorra", "toalla", "fina" -> pone valores recomendados.
    - patron: desfases de los pinchazos fila a fila (efecto ladrillo).
    - borde_min: no deja puntadas más cortas que esto (mm) junto al borde.
    - agujeros: figuras que quedan sin bordar dentro.
    - centro=(x, y): TATAMI CONCÉNTRICO. Las filas son círculos alrededor de ese punto
      (para aros y anillos): las líneas de la aguja quedan paralelas y simétricas.
    """
    preset = TELAS.get(tela, TELAS["normal"])
    separacion = preset["separacion"] if separacion is None else separacion
    largo = preset["largo"] if largo is None else largo
    compensacion = preset["compensacion"] if compensacion is None else compensacion

    anillos = [list(poligono)] + [list(a) for a in agujeros]
    ang = math.radians(angulo)
    cx = sum(p[0] for p in poligono) / len(poligono)
    cy = sum(p[1] for p in poligono) / len(poligono)
    if centro is not None:
        # coordenadas polares: "x" = recorrido sobre el círculo, "y" = radio -> filas = círculos
        ccx, ccy = centro
        th0 = math.atan2(cy - ccy, cx - ccx)
        rm = sum(math.dist(p, centro) for p in poligono) / len(poligono)

        def a_polar(p):
            th = (math.atan2(p[1] - ccy, p[0] - ccx) - th0 + math.pi) % (2 * math.pi) - math.pi
            return (th * rm, math.dist(p, centro))

        def de_polar(q):
            th = q[0] / rm + th0
            return (ccx + q[1] * math.cos(th), ccy + q[1] * math.sin(th))
        poly = [[a_polar(p) for p in _densificar(a)] for a in anillos]
        volver = lambda pts: [de_polar(p) for p in pts]  # noqa: E731
    else:
        poly = [[rotar(p, -ang, (cx, cy)) for p in a] for a in anillos]
        volver = lambda pts: [rotar(p, ang, (cx, cy)) for p in pts]  # noqa: E731

    bloques = []
    # ---- Bajo-puntada (underlay): sujeta la tela y levanta el relleno.
    area = _area(list(poligono)) - sum(_area(list(a)) for a in agujeros)
    if bajo_puntada and area > 12:
        if not agujeros and _es_convexo(list(poligono)):
            # 1) contorno por dentro del borde (solo seguro en figuras convexas)
            bloques.append(corrido(nombre, _encoger(list(poligono), 0.7), largo=2.5,
                                   cerrado=True).puntadas[0])
        # 2) tatami ralo cruzado a 90° y metido 0.7 mm hacia dentro
        rej = relleno(nombre, poligono, angulo=angulo + 90, separacion=2.2, largo=4.5,
                      bajo_puntada=False, compensacion=-0.7, agujeros=agujeros,
                      patron=(0.0, 0.5), borde_min=1.0)
        bloques += rej.puntadas

    # ---- Relleno principal
    for c in _filas(poly, separacion, compensacion):
        pts = []
        for i, (yy, a, b) in enumerate(c):
            ini, fin = (a, b) if i % 2 == 0 else (b, a)
            if pts and math.dist(pts[-1], (ini, yy)) > max(1.5, separacion * 3):
                # escalón de la figura: bordear por dentro si se puede; si no, cortar y saltar
                if _camino_adentro(poly, pts[-1], (ini, yy)):
                    pts += _dividir(pts[-1], (ini, yy), largo)[:-1]
                else:
                    bloques.append(volver(pts))
                    pts = []
            desfase = patron[i % len(patron)] * largo
            pts += _coser_fila(yy, ini, fin, largo, desfase, borde_min)
        if pts:
            bloques.append(volver(pts))

    # limpia puntadas de < 0.3 mm (salen en puntas muy finas de una figura)
    limpios = []
    for b in bloques:
        nb = [b[0]] if b else []
        for q in b[1:]:
            if math.dist(q, nb[-1]) >= 0.3:
                nb.append(q)
        if len(nb) > 1:
            limpios.append(nb)
    return Objeto(nombre, limpios)


def plumete(nombre, poligono, angulo=0, agujeros=(), densidad=0.38, max_puntada=7.0,
            largo_partido=4.5, compensacion=0.25, bajo_puntada=True, centro=None):
    """PLUMETE (satín): cada puntada cruza la figura de borde a borde, sin pinchazos en medio,
    por eso brilla. Si una puntada pasaría de 'max_puntada' (7 mm), se vuelve PLUMETE PARTIDO:
    se le ponen pinchazos escalonados para que no quede flojo ni se enganche.

    - angulo: dirección de las puntadas (grados). Úsalo para columnas rectas.
    - centro=(x, y): plumete RADIAL que gira alrededor de ese punto (para aros y círculos).
    - densidad: distancia entre puntadas (0.35-0.45 mm).
    - bajo_puntada: zigzag ralo debajo (sujeta la tela y levanta el plumete).
    """
    anillos = [list(poligono)] + [list(a) for a in agujeros]
    if centro is not None:
        # Plumete radial: se pasa la figura a coordenadas polares (radio, arco) y allí las
        # filas son rayos que salen del centro.
        ccx, ccy = centro
        mx = sum(p[0] for p in poligono) / len(poligono)
        my = sum(p[1] for p in poligono) / len(poligono)
        th0 = math.atan2(my - ccy, mx - ccx)
        rm = sum(math.dist(p, centro) for p in poligono) / len(poligono)

        def ida(p):
            th = math.atan2(p[1] - ccy, p[0] - ccx) - th0
            th = (th + math.pi) % (2 * math.pi) - math.pi
            return (math.dist(p, centro), th * rm)

        def vuelta(q):
            th = q[1] / rm + th0
            return (ccx + q[0] * math.cos(th), ccy + q[0] * math.sin(th))
        poly = [[ida(p) for p in _densificar(a)] for a in anillos]
    else:
        ang = math.radians(angulo)
        cx = sum(p[0] for p in poligono) / len(poligono)
        cy = sum(p[1] for p in poligono) / len(poligono)
        poly = [[rotar(p, -ang, (cx, cy)) for p in a] for a in anillos]
        vuelta = lambda q: rotar(q, ang, (cx, cy))  # noqa: E731

    def capa(dens, comp, inset_min):
        bloques = []
        for c in _filas(poly, dens, comp):
            pts = []
            for i, (yy, a, b) in enumerate(c):
                ini, fin = (a, b) if i % 2 == 0 else (b, a)
                if pts and math.dist(pts[-1], (ini, yy)) > max(1.5, dens * 3):
                    if _camino_adentro(poly, pts[-1], (ini, yy)):
                        pts += _dividir(pts[-1], (ini, yy), 2.5)[:-1]
                    else:
                        bloques.append(pts)
                        pts = []
                if abs(fin - ini) <= max_puntada:
                    pts += [(ini, yy), (fin, yy)]          # plumete puro
                else:                                     # plumete partido
                    desfase = (0.0, 0.5, 0.25, 0.75)[i % 4] * largo_partido
                    pts += _coser_fila(yy, ini, fin, largo_partido, desfase, inset_min)
            if pts:
                bloques.append(pts)
        return bloques

    bloques = []
    if bajo_puntada:
        bloques += capa(1.8, -0.6, 1.0)        # zigzag de bajo-puntada, metido 0.6 mm
    bloques += capa(densidad, compensacion, 1.2)

    limpios = []
    for b in bloques:
        b = [vuelta(q) for q in b]
        nb = [b[0]]
        for q in b[1:]:
            if math.dist(q, nb[-1]) >= 0.3:
                nb.append(q)
        if len(nb) > 1:
            limpios.append(nb)
    return Objeto(nombre, limpios)


def contorno_plumete(nombre, camino, ancho=1.8, densidad=0.40, cerrado=True, suavizado=0.6):
    """Contorno en PLUMETE (satín) de ancho parejo que sigue cualquier forma, centrado
    sobre la línea. Primero cose una línea al centro (bajo-puntada) y luego el zigzag.
    Las puntadas quedan a igual distancia (densidad) a lo largo de todo el contorno."""
    pts = list(camino) + ([camino[0]] if cerrado else [])
    centro = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        centro += _dividir(a, b, densidad)
    # distancia acumulada para calcular la dirección suavizada en cada punto
    acum = [0.0]
    for a, b in zip(centro, centro[1:]):
        acum.append(acum[-1] + math.dist(a, b))
    total = acum[-1]
    n = len(centro)

    def punto_en(dist):
        if cerrado:
            dist %= total
        dist = min(max(dist, 0), total)
        lo, hi = 0, n - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if acum[mid] <= dist:
                lo = mid
            else:
                hi = mid
        t = 0 if acum[hi] == acum[lo] else (dist - acum[lo]) / (acum[hi] - acum[lo])
        a, b = centro[lo], centro[hi]
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    zig = []
    for i, p in enumerate(centro[:-1] if cerrado else centro):
        a, b = punto_en(acum[i] - suavizado), punto_en(acum[i] + suavizado)
        L = math.dist(a, b) or 1
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        h = ancho / 2
        izq, der = (p[0] + nx * h, p[1] + ny * h), (p[0] - nx * h, p[1] - ny * h)
        zig += [izq, der] if i % 2 == 0 else [der, izq]
    # En esquinas cerradas el lado de adentro se amontona: se saltan los pinchazos que caerían
    # a menos de 0.3 mm del anterior en ese mismo lado (como las "puntadas cortas" de Wilcom).
    limpio = zig[:2]
    for q in zig[2:]:
        if math.dist(q, limpio[-2]) >= 0.3 and math.dist(q, limpio[-1]) >= 0.3:
            limpio.append(q)
    bajo = corrido(nombre, centro, largo=2.0).puntadas[0]  # línea central de bajo-puntada
    return Objeto(nombre, [bajo + limpio])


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
        # linewidth 4 = hilo de 0.4 mm: la vista previa se ve como el grosor real del hilo
        pe.write_png(pat, ruta("png"), {"background": fondo, "linewidth": 4})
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
            f.write("\nLISTA DE OBJETOS (en orden de bordado):\n")
            k = 0
            for c, objs in self.capas:
                for o in objs:
                    k += 1
                    n = sum(len(b) for b in o.puntadas)
                    f.write(f"  {k:>3}. [{c.nombre}] {o.nombre}: {n} puntadas\n")
            f.write("\nREVISIÓN AUTOMÁTICA:\n")
            f.write(f"  Puntadas muy largas (>7 mm): {info['puntadas_muy_largas(>7mm)']}\n")
            f.write(f"  Puntadas muy cortas (<0.3 mm): {info['puntadas_muy_cortas(<0.3mm)']}\n")
            f.write("\nCÓMO PASARLO A .EMB:\n  Wilcom > Archivo > Abrir > este .dst > Archivo > Guardar como > tipo EMB\n")
        return info
