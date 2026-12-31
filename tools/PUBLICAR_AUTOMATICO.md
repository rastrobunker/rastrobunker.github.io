# Publicar automático (Claude por Chrome) sin repetir lo que ya se publicó a mano

Regla del dueño (30-dic-2026): cuando él ponga "publicar automático" en Búnker Nº1, no se puede volver a publicar lo que ella ya publicó o está publicando a mano. Vale para todas las cuentas.

1. Publicar SIEMPRE desde la página del pack (`https://rastrobunker.github.io/pub/<pack>.html`), una pieza a la vez. No sacar la lista `D` del HTML para publicarla de corrido.
2. La página lee la tabla `publicaciones` de Supabase antes de cada pieza y salta lo ya publicado. Mientras una pieza está abierta queda apartada 15 minutos (`rb_apartar`), así el automático y la persona no toman la misma.
3. Tocar "Ya la publiqué" apenas se publica CADA pieza. No marcar todas al final: si se marcan al final, la otra persona no se entera y se repiten.
4. Si dice "Esta ya está publicada" u "Otra persona tiene abierta esta pieza", pasar a la siguiente. No usar "La borré de Marketplace: publicarla de nuevo" sin que el dueño lo pida.
5. Si sale "Sin conexión: no pude revisar", parar hasta que vuelva.
6. Piezas del catálogo fuera de los packs: revisar antes `publicaciones` (filtro `vendedor`), `marketplace.json` y `tools/publicadas_aparte.json`. Registrar cada una en `publicaciones` apenas se publica.
7. Los códigos se pueden reusar: el código bueno de una publicación vieja sale de su referencia en `refs.json`.

Página nueva: `tools/pack_plantilla.html` ya trae el control (`tools/pub_sin_repetir.py` lo pone en páginas viejas).
