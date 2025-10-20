# Descargador de Imágenes de Google

Este script de Python utiliza Playwright para extraer imágenes de Google Imágenes. Permite buscar imágenes, hacer clic en ellas y descargar la versión más grande del diálogo de la imagen o navegar a la página de origen original para descargar la imagen directamente.

## Características

-   Busca imágenes en Google Imágenes para una consulta específica.
-   Descarga imágenes utilizando su atributo `alt` como nombre de archivo (sanitizado para rutas de archivo válidas).
-   Opción para ejecutar el navegador en modo sin cabeza (headless) o visible (headful).
-   Opción para descargar la imagen más grande del diálogo de Google Imágenes.
-   Opción para navegar a la página web de origen original después de hacer clic en una miniatura y descargar la imagen más grande encontrada en esa página con un atributo `alt` coincidente.

## Instalación

1.  **Clona el repositorio (si aplica) o crea el directorio del proyecto:**
    ```bash
    git clone https://github.com/kvl-ballester/extract_google_images.git
    cd download_google_images
    ```

2.  **Crea un entorno virtual (recomendado):**
    ```bash
    python -m venv playwright_env
    source playwright_env/bin/activate  # En Windows, usa `playwright_env\Scripts\activate`
    ```

3.  **Instala las dependencias:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Instala los navegadores de Playwright:**
    ```bash
    playwright install
    ```

## Uso

El script se puede ejecutar desde la línea de comandos. Puedes configurar la consulta de búsqueda, el número máximo de imágenes a descargar, la visibilidad del navegador y si se descarga desde la fuente original.

### Argumentos de `main.py`:

-   `busqueda` (cadena, requerido): La consulta de búsqueda para Google Imágenes (por ejemplo, "ana de armas").
-   `max_imgs` (entero, opcional, predeterminado: 15): El número máximo de imágenes a descargar.
-   `headless` (booleano, opcional, predeterminado: `True`): Si es `True`, el navegador se ejecuta en segundo plano sin una interfaz de usuario visible. Si es `False`, se abrirá una ventana del navegador.
-   `original_source` (booleano, opcional, predeterminado: `False`): Si es `True`, después de hacer clic en una miniatura, el script navegará a la página web original, encontrará la imagen más grande con un atributo `alt` coincidente, la descargará y luego regresará a los resultados de búsqueda. Si es `False`, descargará la imagen más grande directamente del diálogo de Google Imágenes.

### Ejemplos

Para ejecutar el script con la configuración predeterminada (navegador sin cabeza, descarga desde el diálogo):

```bash
python main.py
```

Para ejecutar con un navegador visible y descargar desde el diálogo de la imagen:

```bash
python main.py --headless False
```

Para ejecutar con un navegador visible y navegar a la fuente original para descargar imágenes:

```bash
python main.py --headless False --original_source True
```

Para buscar una consulta diferente y descargar 20 imágenes:

```bash
python main.py --busqueda "gatos" --max_imgs 20
```

**Nota:** Cuando `original_source` es `True`, el script navegará a sitios web externos. Esto podría ser más lento y podría encontrar problemas con la estructura del sitio web o medidas anti-scraping.

## Estructura del Código

-   `download_image(url, filename_base, download_dir)`: Maneja la descarga de una imagen desde una URL dada y la guarda en el directorio especificado con un nombre de archivo base. Infiere la extensión del archivo a partir del encabezado `Content-Type` o usa `.jpg` por defecto.
-   `abrir_google_imagenes(busqueda, max_imgs, headless, original_source)`: La función principal que orquesta la automatización del navegador, la búsqueda de imágenes, el clic y la lógica de descarga.
