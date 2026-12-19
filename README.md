# 🧵 Taller de diseño: bordado, estampado y sublimación

Aquí guardamos todos los diseños y la "memoria" del **Maestro de Bordado**, un agente de
Claude que diseña, revisa y explica todo en palabras sencillas.

## ¿Qué hay aquí?
| Carpeta | Qué contiene |
|---|---|
| `disenos/` | Cada diseño en su carpeta: `.dst` (para Wilcom / máquina Happy), `.pes`, vista previa `.png` y ficha de producción. |
| `herramientas/bordado.py` | El motor que convierte figuras en puntadas. |
| `conocimiento/` | Guías fáciles, glosario, flujo Wilcom → Happy, lista de herramientas de GitHub y bitácora de aprendizaje. |
| `.claude/agents/maestro-bordado.md` | El superagente. |
| `.claude/skills/` | Recetas: nuevo bordado, estampado/sublimación, actualizar conocimiento. |

## Primer diseño: Árbol de Navidad 🎄
![Vista previa](disenos/navidad-arbol/arbol-navidad.png)

6.2 × 8.5 cm · 5 colores · ~2.750 puntadas · ~5 min en máquina (+ cambios de color).
Archivo para la máquina: `disenos/navidad-arbol/arbol-navidad.dst`.

## Segundo diseño: Muñeco de nieve ⛄
![Vista previa](disenos/navidad-muneco-nieve/muneco-nieve.png)

6.9 × 8.7 cm · 6 colores · ~2.900 puntadas. **Bordar en tela de color** (el cuerpo es blanco).
Archivo para la máquina: `disenos/navidad-muneco-nieve/muneco-nieve.dst`.

## Emblema M (diseño original) 🟢
![Vista previa](disenos/emblema-m/emblema-m.png)

8.9 × 8.9 cm · 2 colores (gris plata + verde) · ~7.000 puntadas · tela oscura.
Archivo para la máquina: `disenos/emblema-m/emblema-m.dst`.

## ¿Y el .EMB?
El .EMB es un formato cerrado de Wilcom: solo Wilcom lo crea. Abre el `.dst` en Wilcom y
haz **Archivo > Guardar como > EMB**. Paso a paso: `conocimiento/flujo-wilcom-happy.md`.

## Generar de nuevo un diseño
```bash
pip install -r requirements.txt
python disenos/navidad-arbol/generar.py
```
