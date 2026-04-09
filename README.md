# TizaBot - Scraper de Trabajos Docentes (APD)

Este script automatizado utiliza **Python** y **Selenium** para extraer ofertas de la web de Actos Públicos Digitales, filtrando automáticamente por múltiples distritos, cargos y estados.  
Su objetivo principal es identificar vacantes activas de forma desatendida y **notificarlas automáticamente por Telegram** para facilitar un rápido registro.

---

## 🚀 Requisitos Funcionales

Asegúrate de tener instalado [Python](https://www.python.org/downloads/) en tu computadora. El manejo de paquetes se realiza mediante `requirements.txt`.

## 📦 Instalación

### Método 1: Rápido / Automático (Solo Windows)
Si estás en Windows, podés ahorrar tiempo usando el ejecutable incluido.
1. Clona o descarga esta carpeta en tu computadora.
2. Simplemente **hacé doble clic** en el archivo `Ejecutar_Bot.bat`.
*(Esto creará un entorno virtual automático, instalará los requerimientos y lanzará el bot de una vez).*

### Método 2: Manual (Windows / Linux / macOS)
1. Clona o descarga esta carpeta en tu computadora.
2. Abre la terminal dentro de esta carpeta.
3. Lo ideal es crear un **Entorno Virtual** (opcional pero recomendado) para aislar las dependencias:
   ```bash
   python -m venv venv
   # Activa el entorno según tu sistema operativo:
   .\venv\Scripts\activate      # En Windows
   source venv/bin/activate     # En Linux/macOS
   ```
4. Instala las dependencias necesarias ejecutando:
   ```bash
   pip install -r requirements.txt
   ```
   *(Esto instalará `selenium`, `webdriver-manager`, `requests` y `python-dotenv`).*

---

## ⚙️ Configuración

Este bot ahora es **totalmente personalizable** sin necesidad de tocar el código fuente. Se basa en dos archivos de configuración. Al descargarlo vas a notar que hay archivos `.example`, estos sirven como plantilla base.

### 1. Filtros de Búsqueda (`config.json`)
El archivo `config.json` se utiliza para definir **qué tipo de ofertas** querés buscar. Soporta múltiples búsquedas secuenciales. 
> [!NOTE] 
> Renombrá el archivo `config.example.json` a `config.json` y modificalo a tu gusto (o simplemente ejecutá el bot por primera vez y lo creará automáticamente por vos usando valores por defecto).

Por defecto luce así:

```json
{
    "headless": false,
    "busquedas": [
        {
            "cargo": "PRECEPTOR (/PR)",
            "estado": "PUBLICADA",
            "distritos": [
                "VICENTE LOPEZ",
                "SAN ISIDRO",
                "SAN FERNANDO"
            ]
        },
        {
            "cargo": "EFC",
            "estado": "PUBLICADA",
            "distritos": [
                "VICENTE LOPEZ",
                "SAN ISIDRO",
                "SAN FERNANDO"
            ]
        }
    ]
}
```
* **`headless`**: Si se deja en `false`, verás cómo se abre el navegador Chrome de forma interactiva. Si lo pasás a `true`, el script funcionará de fondo "modo avión", sin ventanas visibles. Mínima distracción.
* **`busquedas`**: Es una lista donde cada elemento es una búsqueda distinta. Podes agregar todas las que necesites anidando bloques `{ "cargo": "...", "estado": "...", "distritos": [...] }`.

### 2. Notificaciones por Telegram (`.env`)
Para que el bot envíe los resultados directamente a tu cuenta de Telegram, necesitas crear tu propio bot y obtener tus credenciales:

**¿Cómo crear el bot y obtener tus datos?**
1. Abrí Telegram y buscá al usuario oficial **[@BotFather](https://t.me/BotFather)**.
2. Mandale el mensaje `/newbot` y seguí los pasos (te pedirá un nombre y un usuario de bot que termine en `bot`).
3. Al terminar, **BotFather te dará un Token** largo (ej. `123456789:ABCdef...`). Ése es tu **`TELEGRAM_TOKEN`**.
4. Ahora, buscá a tu nuevo bot en Telegram y mandale un mensaje cualquiera (ej. "Hola" o dale a "Start" / "Iniciar").
5. Para saber tu número de Chat ID, buscá al bot **[@getmyid_bot](https://t.me/getmyid_bot)** y mandale `/start`. Te va a responder con tu `ID` numérico. Ése es tu **`TELEGRAM_CHAT_ID`**.

**Configurando las credenciales en el proyecto:**
1. Basate en el archivo `.env.example` o guiate acá.
2. Renombralo o creá un archivo nuevo llamado exactamente `.env`.
3. Rellenalo pegando los datos que conseguiste en los pasos anteriores:
   ```env
   TELEGRAM_TOKEN=123456789:ABCdefGHIJklMNopQRSTuvwxyz
   TELEGRAM_CHAT_ID=123456789
   ```
   *(Si dejas estas variables vacías o no creas el archivo, el bot igualmente funcionará normal e imprimirá los resultados en tu consola negra en vez de enviarlos a tu celular).*

---

## ▶️ Uso / Ejecución

Una vez configurado todo (`config.json` y `.env`), tenés varias formas de iniciar el bot:

**Opción A: Script Automático (Windows)**  
Hacé doble clic en el archivo `Ejecutar_Bot.bat`.

**Opción B: Manual**  
Desde la terminal y con el entorno virtual activado, escribí:
```bash
python main.py
```

**Opción C: Docker**  
Si preferís aislarlo en contenedores, podés usar el `Dockerfile` preconfigurado:
```bash
docker build -t tizabot .
docker run -d --name mi-tizabot tizabot
```

**Opción D: Nube Automática y Gratuita (GitHub Actions)**  
Si querés que el bot corra solo de fondo sin tener tu PC prendida (cada 4 horas):
1. Asegurate de que en tu `config.json` el valor `"headless"` sea `true`.
2. Subí este proyecto a un repositorio tuyo de **GitHub**.
3. En GitHub, andá a **Settings > Secrets and variables > Actions** y creá dos "Repository secrets": `TELEGRAM_TOKEN` (tu token) y `TELEGRAM_CHAT_ID` (tu chat id).
4. El archivo ya incluido en `.github/workflows/tizabot.yml` hará que GitHub ejecute el bot mágicamente en la nube.

### ¿Qué ocurre bajo el capó?
El bot abrirá Chrome (salvo que uses `headless: true`), y de forma desatendida interactuará con la página ingresando uno por uno los distritos y los cargos especificados en el archivo de configuración.  
Por cada resultado exitoso, extraerá la escuela o cargo y la dirección designada, agrupando las ofertas por distrito y enviando un mensaje condensado y ordenado por **Telegram** al instante.

Además el bot posee **auto-recuperación** en el caso de que tu Driver de caché local en Windows se detecte corrupto (Error de compatibilidad 193 o similar), eliminándolo e instalándolo desde cero para no interrumpir tu trabajo.

---

## 🛠️ Archivos del Proyecto
* `main.py` - Archivo principal y motor del recabador.
* `Ejecutar_Bot.bat` - Script mágico de acceso rápido para Windows (instala dependencias y corre el bot).
* `Dockerfile` - Archivo y receta lista para construir imágenes Docker.
* `.github/workflows/tizabot.yml` - Instrucciones para ejecutar el bot de forma gratuita en la nube de GitHub.
* `config.example.json` - Plantilla base para tus parámetros (renombrar a `config.json`).
* `.env.example` - Plantilla base para tus llaves secretas de Telegram (renombrar a `.env`).
* `requirements.txt` - Lista los paquetes de Python necesarios.
* `.gitignore` - Archivos ignorados (evita subir `.env` y `config.json`).
* `README.md` - Instrucciones de uso.

---

Desarrollado por JSoza