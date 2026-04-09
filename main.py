import time
import json
import os
import requests
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import traceback
import sys
import subprocess

def ensure_venv_and_deps():
    if sys.prefix == sys.base_prefix:
        print("⚠️ No estás en un entorno virtual. Verificando/creando 'venv' automáticamente...")
        venv_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv")
        python_executable = os.path.join(venv_dir, "Scripts", "python.exe") if os.name == 'nt' else os.path.join(venv_dir, "bin", "python")
        
        if not os.path.exists(python_executable):
            print("Creando entorno virtual 'venv'...")
            subprocess.check_call([sys.executable, "-m", "venv", "venv"])
            
            print("Instalando dependencias...")
            subprocess.check_call([python_executable, "-m", "pip", "install", "--upgrade", "pip"])
            subprocess.check_call([python_executable, "-m", "pip", "install", "-r", "requirements.txt"])
            
        print("Relanzando script dentro del entorno virtual...")
        subprocess.check_call([python_executable] + sys.argv)
        sys.exit(0)
    else:
        print("✅ Ejecutando dentro del entorno virtual.")

ensure_venv_and_deps()


def wait_and_click(driver, by, value, timeout=15):
    element = WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((by, value))
    )
    # Scroll al elemento por si está oculto
    driver.execute_script("arguments[0].scrollIntoView(true);", element)
    time.sleep(0.5) # Esperar a que terminen animaciones de UI
    
    # Asegurar que sea clickeable
    element = WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, value))
    )
    
    try:
        element.click()
    except ElementClickInterceptedException:
        driver.execute_script("arguments[0].click();", element)

def wait_and_send_keys(driver, by, value, keys, timeout=15):
    element = WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located((by, value))
    )
    element.clear()
    element.send_keys(keys)
    time.sleep(1) # Esperar a que el autocomplete jQuery reaccione y haga el fetch

def clear_wdm_cache():
    import shutil
    import os
    from pathlib import Path
    
    # Directorio por defecto de wdm en windows
    cache_path = Path.home() / '.wdm'
    if cache_path.exists():
        print("Borrando caché corrupta de webdriver-manager...")
        try:
            shutil.rmtree(cache_path)
            print("Caché borrada exitosamente.")
        except Exception as e:
            print(f"No se pudo borrar la caché manual: {e}")

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def enviar_mensaje_telegram(mensaje):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": mensaje,
        "parse_mode": "HTML"
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code != 200:
            print(f"⚠️ Error enviando a Telegram: {response.text}")
    except Exception as e:
        print(f"⚠️ Error de red al intentar enviar mensaje por Telegram: {e}")

def main():
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
    except FileNotFoundError:
        print("Archivo config.json no encontrado. Creando uno por defecto...")
        config = {
            "headless": False,
            "busquedas": [
                {
                    "cargo": "PRECEPTOR (/PR)",
                    "estado": "PUBLICADA",
                    "distritos": ["VICENTE LOPEZ", "SAN ISIDRO", "SAN FERNANDO"]
                }
            ]
        }
        with open("config.json", "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
            
    # Extraer parámetros según la nueva estructura
    headless_mode = config.get("headless", False)
    
    busquedas = config.get("busquedas", [])
    if not busquedas and "busqueda" in config:
        busquedas = [config["busqueda"]] # Fallback por si usan formato viejo

    print("Iniciando ChromeDriver...")
    
    # Manejo de error de caché corrupta de webdriver manager (WinError 193 u otro)
    try:
        service_path = ChromeDriverManager().install()
        service = Service(service_path)
    except OSError as e:
        print(f"Detectado problema al descargar/leer el ChromeDriver ({e}).")
        clear_wdm_cache()
        print("Reintentando descarga del ChromeDriver...")
        service_path = ChromeDriverManager().install()
        service = Service(service_path)
        
    options = webdriver.ChromeOptions()

    if headless_mode:
        options.add_argument('--headless') # Ejecutar de fondo sin interfaz gráfica
    
    # Opciones críticas para que funcione en servidores como Render / Docker / Linux
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    
    # Suprimir logs y errores inofensivos de Chromium en consola
    options.add_argument('--log-level=3')
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    
    # Forzar maximizado
    options.add_argument('--start-maximized') 
    
    driver = webdriver.Chrome(service=service, options=options)
    driver.maximize_window() # Maximizar ventana por método post-inicio
    
    try:
        url_base = "http://servicios.abc.gov.ar/actos.publicos.digitales/"
        print(f"Navegando a {url_base}...")
        driver.get(url_base)

        # 1. Cerrar Modal de Atención
        print("Cerrando modal de atención (esperando que aparezca y clickeando botón cerrar)...")
        time.sleep(1) # Dar tiempo a que la animación de boostrap termine
        try:
            # Buscar el modal con ID popUpModal descubierto
            close_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "#popUpModal button.close"))
            )
            close_btn.click()
            print("Modal cerrado haciendo click.")
            time.sleep(0.5)
        except Exception as e:
            print("No se pudo cerrar con click ordinario, intentando ocultar con JavaScript resguardos...")
            # Plan B: Ocultar forzosamente backdrops y el popup si sigue estorbando
            driver.execute_script('''
                var modals = document.querySelectorAll('.modal');
                modals.forEach(el => el.style.display = 'none');
                var backdrops = document.querySelectorAll('.modal-backdrop');
                backdrops.forEach(el => el.remove());
                var m = document.getElementById('popUpModal');
                if(m) m.style.display = 'none';
            ''')
            time.sleep(0.5)

        # Función helper para seleccionar filtros
        def aplicar_filtro(data_target, input_id, texto_busqueda, modal_cerrar_selector):
            print(f"Abriendo filtro {texto_busqueda}...")
            # Clicar el botón de 'FILTRAR' verde que abre el modal de autocompletado
            try:
                wait_and_click(driver, By.CSS_SELECTOR, f"button[data-target='{data_target}']")
                
                # Escribir en el input dentro del modal
                wait_and_send_keys(driver, By.ID, input_id, texto_busqueda)
                
                # El selector busca cualquier item del autocomplete que contenga el texto
                xpath_opcion = f"//ul[contains(@class, 'ui-autocomplete')]//div[contains(@class, 'ui-menu-item-wrapper') and contains(text(), '{texto_busqueda}')]"
                
                # Esperar específicamente a que la lista de sugerencias sea visible y clickearla con JS para no fallar
                print(f"Seleccionando opción {texto_busqueda}...")
                elemento_lista = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.XPATH, xpath_opcion))
                )
                driver.execute_script("arguments[0].click();", elemento_lista)
                time.sleep(0.5)
            except TimeoutException:
                print(f"⚠️ No se encontró la opción '{texto_busqueda}' (puede no haber vacantes activas)")
                return False
            finally:
                # Cerrar el modal del filtro actual
                try:
                    btn_cerrar_modal = WebDriverWait(driver, 3).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, modal_cerrar_selector))
                    )
                    driver.execute_script("arguments[0].click();", btn_cerrar_modal)
                except:
                    pass
                time.sleep(0.5)
            return True

        # Función para verificar si un distrito encontró ofertas
        def buscar_ofertas_en_distrito(distrito, cargo_buscado, estado_buscado):
            print(f"\n==========================================")
            print(f"BÚSQUEDA PARA EL DISTRITO: {distrito} ({cargo_buscado})")
            print(f"==========================================")
            
            # Recargar la página para limpiar los filtros completamente y asegurar un entorno limpio
            driver.refresh()
            time.sleep(1)
            
            # Intentar cerrar el modal de atención nuevamente, ya que recargamos la página
            try:
                WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#popUpModal button.close"))).click()
                time.sleep(0.5)
            except:
                pass 
                
            # 1. Aplicar Filtro Distrito
            distrito_ok = aplicar_filtro(".autocomplete-distrito-modal", "autocompleteDistritoQuery", distrito, ".autocomplete-distrito-modal button.close")
            if not distrito_ok:
                print(f"-> Salteando búsqueda. No se pudo seleccionar el distrito {distrito}.")
                return

            # 2. Aplicar Filtro Cargo
            aplicar_filtro(".autocomplete-cargo-modal", "autocompleteCargoQuery", cargo_buscado, ".autocomplete-cargo-modal button.close")

            # 3. Aplicar Filtro Estado
            estado_ok = aplicar_filtro(".autocomplete-estado-modal", "autocompleteEstadoQuery", estado_buscado, ".autocomplete-estado-modal button.close")
            
            if not estado_ok:
                print(f"\n--- RESULTADOS PARA {distrito} ---")
                print("Actualmente no hay ofertas PUBLICADAS con estos filtros en este distrito.")
                return

            # Esperar a que carguen los resultados
            print(f"Esperando a que carguen las ofertas de {distrito}...")
            time.sleep(1.5) 

            # Extraer Datos Solicitados
            print(f"\n--- RESULTADOS PARA {distrito} ---")
            cards = driver.find_elements(By.CSS_SELECTOR, "div.card[data-iddetalle]")
            
            if not cards:
                print("No se encontraron ofertas con los filtros aplicados.")
            else:
                print(f"Se encontraron {len(cards)} ofertas en {distrito}.")
                
                mensajes_ofertas = []
                for i, card in enumerate(cards, 1):
                    try:
                        # Extraer Identificador de la Escuela/Cargo
                        identificador = card.find_element(By.CSS_SELECTOR, ".dni").text.strip()
                    except:
                        identificador = "Desconocido"
                    
                    domicilio = "No especificado"
                    try:
                        # Buscar todos los elementos informativos del cuerpo de la tarjeta
                        filas_info = card.find_elements(By.CSS_SELECTOR, ".cardCuerpo div.ordenCuerpo p")
                        for fila in filas_info:
                            # Si la fila tiene el icono de mapa o contiene la palabra Domicilio, extraer el texto
                            text_html = fila.get_attribute('innerHTML')
                            if 'fa-map-marker-alt' in text_html or 'Domicilio:' in text_html:
                                domicilio = fila.text.replace("Domicilio:", "").strip()
                                break
                    except:
                        pass
                    
                    print(f"\n[{i}] OFERTA ENCONTRADA")
                    print(f"    -> Escuela/Cargo: {identificador}")
                    print(f"    -> Domicilio:     {domicilio}")
                    # Añadir al resumen para Telegram
                    mensajes_ofertas.append(f"🏫 <b>{identificador}</b>\n📍 {domicilio}")
                
                # Despachar mensaje por Telegram si hay resultados
                if mensajes_ofertas:
                    mensaje_tlg = f"🚨 <b>{len(cards)} OFERTA(S) PUBLICADA(S)</b>\n"
                    mensaje_tlg += f"📌 <b>Distrito:</b> {distrito}\n"
                    mensaje_tlg += f"💼 <b>Cargo:</b> {cargo_buscado}\n\n"
                    mensaje_tlg += "\n\n".join(mensajes_ofertas)
                    mensaje_tlg += f"\n\n🔗 <a href='{url_base}'>Ir a ABC / Actos Públicos</a>"
                    enviar_mensaje_telegram(mensaje_tlg)

        # Mensaje de arranque
        total_busquedas = sum(len(b.get("distritos", [])) for b in busquedas)
        enviar_mensaje_telegram(f"🤖 <b>Iniciando búsqueda en ABC</b>...\n\nRevisando <b>{total_busquedas}</b> filtros")

        # Ejecutar búsquedas
        for bsq in busquedas:
            cargo_actual = bsq.get("cargo", "")
            estado_actual = bsq.get("estado", "PUBLICADA")
            distritos_actuales = bsq.get("distritos", [])
            for dist in distritos_actuales:
                buscar_ofertas_en_distrito(dist, cargo_actual, estado_actual)

        # Mensaje de finalización
        enviar_mensaje_telegram("✅ <b>Búsqueda de vacantes finalizada.</b>")

    except Exception as e:
        print(f"\nOcurrió un error:")
        traceback.print_exc()
    finally:
        print("\nCerrando navegador...")
        # input("Presiona Enter para cerrar el navegador...")
        driver.quit()

if __name__ == "__main__":
    main()
