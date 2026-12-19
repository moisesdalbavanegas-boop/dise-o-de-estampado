# Guía rápida de bordado

## Tipos de puntada
- **Relleno (tatami)**: muchas filas paralelas que llenan un área. Para fondos y figuras grandes.
- **Satin (raso)**: puntadas de lado a lado, brillantes. Para bordes, letras y franjas de 1.5 a 8 mm.
- **Corrido (running)**: una línea simple. Para detalles finos y como "bajo-puntada".
- **Bajo-puntada (underlay)**: puntadas debajo que sujetan la tela antes del relleno. Evita arrugas.

## Números seguros
| Cosa | Valor normal |
|---|---|
| Separación del relleno (densidad) | 0.40–0.45 mm (más grande = menos hilo) |
| Largo de puntada de relleno | 3–4 mm |
| Ancho de satin | 1.5–8 mm |
| Letra más pequeña legible | 5 mm de alto |
| Puntada más larga permitida | 7 mm (más larga se engancha) |
| Puntada más corta | 0.3 mm (más corta rompe el hilo) |
| Compensación de tirón | 0.2–0.3 mm (la tela "encoge" el bordado) |

## Telas
- Camiseta (punto, se estira): menos densidad, estabilizador de corte, puntada más corta.
- Gorra: diseño ≤ 5.5 cm de alto, bordar del centro hacia afuera y de abajo hacia arriba.
- Toalla/felpa: usar una capa "topping" soluble encima para que no se hunda el hilo.

## Tiempo
Una Happy borda ~600–800 puntadas por minuto. 10.000 puntadas ≈ 15 min.

## Tatami bien hecho (relleno parejo)
1. **Pinchazos en cuadrícula fija**: todas las filas usan la misma cuadrícula, corrida por un
   patrón (0, ½, ¼, ¾ del largo). Así se ve como ladrillos ordenados y no aparecen rayas diagonales.
2. **Sin puntaditas en el borde**: ninguna puntada menor de 1 mm junto al borde (hacen bulto y rompen hilo).
3. **Bajo-puntada siempre en áreas > 12 mm²**: tatami ralo cruzado a 90°, metido 0.7 mm hacia dentro;
   y contorno interior solo en figuras convexas.
4. **Densidad y largo según la tela** (`tela=` en `relleno()`): normal 0.40/3.5, camiseta 0.45/3.0,
   gorra 0.40/3.0, toalla 0.38/3.5, tela fina 0.50/3.0. Compensación 0.15–0.30 mm.
5. **Dirección**: cambiar el ángulo entre figuras vecinas para que se distingan con la luz.

## Plumete (satín)
- Cada puntada cruza la figura de borde a borde: brilla más que el tatami.
- **Máximo 7 mm de ancho**. Más ancho → **plumete partido** (pinchazos escalonados escondidos).
- Mínimo ~1.5 mm de ancho (más fino → usar puntada triple).
- Dirección: atravesada a la columna. En aros y curvas, **radial** (gira con la forma).
- Bajo-puntada: zigzag ralo (1.8 mm) metido 0.6 mm. Densidad 0.35–0.40 mm. Compensación 0.25 mm.
- En `bordado.py`: `plumete(nombre, figura, angulo=..)` o `plumete(..., centro=(x, y))` para radial.

## Uniones entre piezas (para que no queden huecos)
- La tela encoge al bordar: dos piezas que solo "se tocan" dejan un hueco al terminar.
- **Traslape de 0.5–0.8 mm**: la pieza de ATRÁS se mete por DEBAJO de la de adelante, solo donde
  se tocan (nunca dentro de líneas de separación del diseño).
- Plumete ancho e inclinado: densidad **0.35 mm** (el DST redondea cada pinchazo a 0.1 mm y en
  ángulos como 26° algunas filas quedan más separadas).
- Revisar siempre con lupa: `python herramientas/vista_lupa.py archivo.dst lupa.png 30`.

## Secuencia de bordado (orden)
1. De atrás hacia adelante: fondos y piezas que quedan "debajo" primero.
2. Rellenos antes que contornos: el marco/contorno siempre al final, encima.
3. Agrupar por color: tantos cambios como colores. Cada cambio extra = tiempo y cortes de hilo.
4. Dentro de un color, coser piezas vecinas seguidas para saltos cortos.
