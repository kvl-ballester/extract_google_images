from playwright.sync_api import sync_playwright
import time
import requests
import os
import base64
import re
import shutil

def download_image(url, filename_base, download_dir="results"):
    if not os.path.exists(download_dir):
        os.makedirs(download_dir)
    
    filepath = None
    extension = 'jpg' # Default extension
    
    if url.startswith("data:image"):
        match = re.match(r"data:image/(?P<type>[^;]+);base64,(?P<data>.+)", url)
        if match:
            image_type = match.group("type")
            base64_data = match.group("data")
            
            if image_type == "png":
                extension = "png"
            elif image_type == "gif":
                extension = "gif"
            elif image_type == "webp":
                extension = "webp"
            
            filepath = os.path.join(download_dir, f"{filename_base}.{extension}")
            try:
                decoded_data = base64.b64decode(base64_data)
                with open(filepath, 'wb') as f:
                    f.write(decoded_data)
                print(f"Descargada: {filename_base}.{extension}")
            except Exception as e:
                print(f"Error al decodificar y guardar data URL {filename_base}.{extension}: {e}")
        else:
            print(f"Error: No se pudo parsear la data URL para {filename_base}")
    else:
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            content_type = response.headers.get('Content-Type')
            if content_type and 'image/' in content_type:
                if 'jpeg' in content_type:
                    extension = 'jpg'
                elif 'png' in content_type:
                    extension = 'png'
                elif 'gif' in content_type:
                    extension = 'gif'
                elif 'webp' in content_type:
                    extension = 'webp'
            
            filepath = os.path.join(download_dir, f"{filename_base}.{extension}")
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"Descargada: {filename_base}.{extension}")
        except Exception as e:
            print(f"Error al descargar {url}: {e}")
            return None
    return filepath


def abrir_google_imagenes(busqueda, max_imgs=15, headless=True):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        
        termino = busqueda.replace(" ", "+")
        url = f"https://www.google.com/search?tbm=isch&q={termino}"
        page.goto(url)

        try:
            page.locator("button:has-text('Aceptar todo')").click(timeout=2000)
        except:
            pass

        seen_imgs = set()
        clicked_count = 0

        # Ensure results_thumbnails directory exists and is empty
        if os.path.exists("results_thumbnails"):
            shutil.rmtree("results_thumbnails")
        os.makedirs("results_thumbnails")

        while clicked_count < max_imgs:
            images = page.query_selector_all("#search img")
            images = [img for img in images if int(img.get_attribute("width")) > 50]

            for img in images:
                if clicked_count >= max_imgs:
                    break

                src = img.get_attribute("src")
                if not src or src in seen_imgs:
                    continue

                seen_imgs.add(src)
                try:
                    img.scroll_into_view_if_needed()
                    
                    page.evaluate("""(element) => {
                        element.addEventListener('click', (e) => {
                            e.preventDefault();
                        }, { once: true });
                        element.click();
                    }""", img)
                    clicked_count += 1
                    print(f"Clickeada imagen {clicked_count}")

                    alt_text = img.get_attribute("alt")
                    if not alt_text:
                        alt_text = f"imagen_sin_alt_{clicked_count}"
                    
                    sanitized_filename = re.sub(r'[^\w\-_\. ]', '', alt_text)
                    sanitized_filename = sanitized_filename.strip()
                    if not sanitized_filename:
                        sanitized_filename = f"imagen_generica_{clicked_count}"
                    
                    max_filename_length = 100
                    if len(sanitized_filename) > max_filename_length:
                        sanitized_filename = sanitized_filename[:max_filename_length]

                    larger_image_src = None

                    try:
                        dialog_selector = "div[role='dialog'] >> div[role='dialog']"
                        page.wait_for_selector(dialog_selector, timeout=5000)
                        
                        dialog_images = page.query_selector_all(f"{dialog_selector} img")
                        
                        for dialog_img in dialog_images:
                            dialog_alt_text = dialog_img.get_attribute("alt")
                            if dialog_alt_text == alt_text:
                                larger_image_src = dialog_img.get_attribute("src")
                                break
                        
                        if larger_image_src:
                            download_image(larger_image_src, sanitized_filename, download_dir="results_thumbnails")
                        else:
                            download_image(src, sanitized_filename, download_dir="results_thumbnails")
                        
                        page.keyboard.press("Escape")
                        time.sleep(1)
                    except Exception as e:
                        print(f"Error al procesar el diálogo de imagen para '{alt_text}': {e}")
                        # If dialog processing fails, just download the original thumbnail
                        download_image(src, sanitized_filename, download_dir="results_thumbnails")

                    time.sleep(3)
                except Exception as e:
                    print("No se pudo clickear:", e)
                    continue
            
            page.evaluate("window.scrollBy(0, window.innerHeight)")
            time.sleep(2)

        input("Proceso completado. Pulsa Enter para cerrar el navegador...")
        browser.close()

if __name__ == "__main__":
    # Example usage:
    # To run with a visible browser:
    # abrir_google_imagenes("ana de armas", headless=False)
    # To run in headless mode (default):
    abrir_google_imagenes("ana de armas", headless=False)
