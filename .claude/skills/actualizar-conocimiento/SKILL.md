---
name: actualizar-conocimiento
description: Buscar en GitHub herramientas nuevas de bordado, estampado y sublimación y actualizar conocimiento/repositorios-github.md. Lo corre la tarea programada semanal.
---
# Actualizar el conocimiento

1. Busca con `gh search repos "<tema>" --sort updated --limit 15` para: embroidery, embroidery digitizing,
   pyembroidery, inkstitch, DST embroidery, wilcom, sublimation printing, DTF, screen printing separation, halftone.
2. Compara con `conocimiento/repositorios-github.md`. Agrega solo lo útil y real (código, no solo un README).
   **Descarta y marca como peligroso** cualquier repo que ofrezca Wilcom/Embird "gratis", "full", "crack" o instaladores sospechosos.
3. Si `pip index versions pyembroidery` muestra versión nueva, actualiza `requirements.txt` y prueba
   `python disenos/navidad-arbol/generar.py` (debe dar 0 puntadas largas/cortas).
4. Agrega una línea con la fecha y lo encontrado en `conocimiento/bitacora-aprendizaje.md`.
5. Commit con mensaje en español y push a `main`.
