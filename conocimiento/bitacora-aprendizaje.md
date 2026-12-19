# Bitácora de aprendizaje
(El agente anota aquí lo que aprende. Lo más nuevo arriba.)

- **2026-12-19** — Secuencia de bordado: los contornos (marco) van SIEMPRE al final, encima de los
  rellenos; agrupar por color para tener tan pocos cambios como colores (3 colores = 3 cambios, no 7).
- **2026-12-19** — "Líneas de la aguja simétricas": aros con tatami CONCÉNTRICO (`relleno(centro=)`),
  piezas rectas con filas a lo largo de la pieza; marco con `contorno_plumete()` (ancho parejo,
  línea central de bajo-puntada, salta pinchazos amontonados en esquinas cerradas).
- **2026-12-19** — La ficha ahora trae lista de objetos con puntadas (como la ventana de Wilcom).
- **2026-12-19** — El usuario prefiere relleno de UN color + color del marco (sin sombras ni degradados).
- **2026-12-19** — Corrección del usuario: "mejora los ángulos, quedan espacios". Causa: piezas con
  distinta dirección de plumete solo se tocaban. Regla nueva: traslape 0.6 mm de la pieza de atrás
  por debajo de la de adelante; densidad 0.35 en plumete ancho/inclinado; revisar con vista_lupa.
- **2026-12-19** — El usuario pidió dominar bien el tatami. Se corrigió el motor: los pinchazos
  ahora siguen una cuadrícula fija con patrón 0-½-¼-¾ (antes cada fila arrancaba desde su borde y
  quedaba desordenado), sin puntadas < 1 mm en el borde, bajo-puntada correcta en figuras cóncavas
  y valores por tipo de tela. La vista previa ahora dibuja el hilo de 0.4 mm (grosor real).
- **2026-12-19** — "Plumete" = puntada satín. Nueva función `plumete()` con ángulo fijo, radial para
  aros y plumete partido automático > 7 mm. Para logos: dividir en piezas (aro, palos, travesaño) y
  dar a cada una su dirección; coser de atrás hacia adelante.
- **2026-12-19** — Para calcar un logo, pedir la imagen PLANA (2 colores, sin brillos ni rayones):
  sale uniforme al primer intento. Las fotos con efecto metálico salen con bordes irregulares.
- **2026-12-19** — Al usuario no le gustó el logo calcado de una foto (bordes irregulares). Lección:
  para logos que se vean "uniformes" hay que dibujar con geometría exacta (círculos de 120 lados,
  rectas, grosores iguales), no calcar fotos con brillo/rayones. Emblema M hecho así: le gustó el plan.
- **2026-12-19** — Logos desde imagen: separar el metal con el canal ROJO (el brillo verde casi no
  tiene rojo), suavizar la máscara y descartar huecos < 15 mm² (son rayones, no huecos reales).
  Cuando una letra pasa "por delante" de un círculo, coser una línea de separación de otro color.
- **2026-12-19** — Motor: `relleno(..., agujeros=[...])` para figuras con huecos (bajo-puntada en
  rejilla) y limpieza automática de puntadas < 0.3 mm.
- **2026-12-19** — Logos de marcas registradas (Marvel, equipos, etc.) van en `privado/` (no se suben
  al repo público). Uso personal OK; para vender hace falta licencia.
- **2026-12-19** — Muñeco de nieve: el blanco sobre blanco no se ve. Regla: diseños con mucho
  blanco van en tela de color, y la vista previa se hace sobre el color de la tela (`exportar(fondo=...)`).
- **2026-12-19** — Blanco sobre tela oscura: apretar el relleno a 0.38 mm para que no se transparente.
- **2026-12-19** — Motor mejorado: las puntadas de amarre ahora van hacia dentro de la figura (antes
  dejaban rayitas por fuera) y el relleno bordea por dentro en orillas curvas en vez de cortar el hilo.
- **2026-12-19** — Nueva puntada `triple()` (va, vuelve y va): para ramas, copos, boca, tallos.
- **2026-12-19** — Inicio del taller. Máquina: Happy; programa: Wilcom. Se confirmó que ningún
  programa libre escribe .EMB: se entrega .DST y se guarda como EMB en Wilcom.
- **2026-12-19** — Error encontrado y corregido en el motor: en figuras con "escalones" (pisos del
  árbol) el relleno cruzaba por fuera con puntadas de 35–42 mm. Ahora corta y salta.
- **2026-12-19** — Error de diseño corregido: las guirnaldas se salían del borde del pino. Regla:
  todo adorno debe quedar dentro de su figura base; calcular el ancho de la figura a esa altura.
- **2026-12-19** — Puntadas de amarre de 0.3 mm marcaban "muy cortas"; se subieron a 0.4 mm.
