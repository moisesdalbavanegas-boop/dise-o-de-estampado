---
name: nuevo-bordado
description: Crear un diseño de bordado nuevo (DST para Wilcom y máquina Happy) a partir de una idea, formas simples o un dibujo. Úsalo cuando el usuario pida "hazme un bordado de...".
---
# Crear un bordado nuevo

1. Pregunta (o decide con sentido común): tamaño final en cm, prenda/tela, colores.
2. Copia `disenos/navidad-arbol/generar.py` como plantilla en `disenos/<nombre>/generar.py`.
3. Dibuja con figuras en mm (eje Y hacia abajo): `relleno()` para áreas, `satin()` para
   bordes/franjas de 1.5–8 mm, `corrido()` para líneas finas. Ordena colores de fondo a frente.
4. Corre `python disenos/<nombre>/generar.py`.
5. Revisa: la ficha debe dar 0 puntadas >7 mm y 0 <0.3 mm; mira el `.png`.
   Verifica que nada se salga de su figura de base. Si hay error, corrígelo y repite.
6. Entrega explicando: qué hice / qué corregí / pasos en Wilcom (ver `conocimiento/flujo-wilcom-happy.md`).
7. Anota lo aprendido en `conocimiento/bitacora-aprendizaje.md`. Haz commit y push.
