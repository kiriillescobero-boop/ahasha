# Cómo hacer láminas nuevas para Pinta en Calma

La app «Pinta en Calma» descarga sola todo lo que hay en `laminas/` (lee `laminas/indice.tsv`).
Cada lámina nueva se hace con la IA de Canva y se convierte aquí. Todo en español.

## Qué lámina toca

1. Lee `taller/temas.tsv` (en orden) y `laminas/indice.tsv`.
2. Toca la primera fila de `temas.tsv` cuya pareja categoría-número **no** esté en `laminas/indice.tsv`.
3. Si `taller/pendientes.tsv` tiene una lámina a medias (ya generada o ya con diseño), termina esa primero, reutilizando su media id o su diseño, sin volver a generarla.

## Pasos con Canva (conector de Canva)

1. **Generar** con `generate-image`, `aspectRatio` = `SQUARE_1_1`, y este texto:
   - Categorías animal, paisaje, otono y relax:
     `Ilustración vectorial plana para pintar por números, estilo app de colorear: {descripción}, colores planos sin degradados, zonas de color bien definidas, sombras y luces hechas con zonas planas de color, fondo con mucho detalle, sin texto`
   - Categoría mandala:
     `Mandala circular simétrico muy detallado para pintar por números: {descripción}, colores planos sin degradados, zonas de color bien definidas, luces y sombras hechas con zonas planas, fondo decorado, sin texto`
2. **Recoger** con `get-generate-image-job` (esperar y repetir si está PENDING). Apunta el media id y la ruta de la miniatura en `taller/pendientes.tsv`.
3. **Diseño** con `create-design`: brief `Lámina cuadrada que muestra solo esta imagen a página completa, tal cual, sin texto ni ningún otro elemento.`, format `Instagram Post (Square)`, `references` = **solo** ese media id (con varias referencias Canva inventa fotos que no tienen nada que ver). Esperar unos 40 s y consultar `get-create-design-async-job`. Apunta el id del diseño en `pendientes.tsv`.
4. **Exportar** con `export-design`: png, width 1080, height 1080, **pages [2]** (la página 1 sale en blanco).
5. **Descargar**: `python3 taller/bajar.py /tmp/hd/<cat>-<n>.png "<URL>" <miniatura.png>`. Si dice EN BLANCO, exporta la página 1.
6. **Mirar la imagen** (leerla) y comprobar que es el tema pedido, cuadrada, bonita y sin texto. Si sale mal (texto, foto real, cosa rara), descártala, apúntalo en `pendientes.tsv` y genera otra vez ese tema una sola vez.
7. **Publicar**: `python3 taller/publicar.py /tmp/hd/<cat>-<n>.png <cat> <n> "<título>"` desde la raíz del repo.
8. Quita la fila de `pendientes.tsv`, haz commit (`Lámina nueva: <título>`) y push. Un commit por lámina, para que la app la reciba cuanto antes.

## Freno de Canva

- Canva deja más o menos una acción cada 5 minutos. Si responde «cooling down» o `quota_cooldown`, espera 5 minutos (`sleep 300`) y vuelve a probar. No repitas sin esperar.
- Si Canva dice que no quedan créditos o falla 3 veces seguidas lo mismo, para, deja apuntado lo pendiente en `pendientes.tsv`, haz commit y termina.
- En cada sesión haz como mucho 6 láminas o 80 minutos de trabajo, lo que llegue antes.

## Reglas

- Solo se toca este repositorio. No se publica nada en Google Play ni se generan APKs.
- No borres láminas ya publicadas (la gente puede tenerlas a medias).
- Las categorías válidas son: animal, paisaje, mandala, otono, relax.
- Los números de animal, paisaje y mandala empiezan en 21 (del 1 al 20 ya vienen dentro de la app).
