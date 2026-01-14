import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# -------------------------------------------------------
# CONFIGURACIÓN DE SELENIUM
# -------------------------------------------------------

chrome_options = Options()
#chrome_options.add_argument("--headless")  
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

service = Service()  # "./chromedriver" Ruta del chromedriver en tu proyecto
driver = webdriver.Chrome(service=service, options=chrome_options)

wait = WebDriverWait(driver, 10)

# -------------------------------------------------------
# 1) CARGAR LA PÁGINA INICIAL
# -------------------------------------------------------

url = "https://www.precisa.com.pe/"
driver.get(url)
#time.sleep(6)

# -------------------------------------------------------
# 2) HACER SCROLL HASTA LA SECCIÓN DE PRUEBAS
# -------------------------------------------------------

#driver.execute_script("window.location.href='#pruebas';")
time.sleep(6)
driver.execute_script("document.body.style.zoom='70%'")

# Hacer scroll suave varias veces (necesario en esta web)
for i in range(6):
    driver.execute_script("window.scrollBy(0, 310);")
    time.sleep(0.8)

driver.execute_script("window.scrollBy(0, -420);")

time.sleep(10)

# -------------------------------------------------------
# 3) ESPERAR QUE LA TABLA EXISTA
# -------------------------------------------------------

try:
    table = wait.until(
        EC.presence_of_element_located((By.ID, "tbPruebas"))
    )
except:
    print("❌ La tabla NO cargó. Puede requerir más scroll o tiempo.")
    driver.quit()
    exit()

# Detectar última página
ultima_pagina = 90
#ultima_pagina = 90  # según tu ejemplo

data = []

time.sleep(5)
for pagina in range(1, ultima_pagina + 1):

    #time.sleep(1)

    print(f"Iniciamos a{pagina-1} de {ultima_pagina}")
    id_pagina = f"a{pagina-1}"  # el ID de cada span
    try:
        #driver.execute_script("window.scrollBy(0, -200);")   -- Ya no necesario
        boton = driver.find_element(By.ID, id_pagina)
        boton.click()
        #driver.execute_script("window.scrollBy(0, -400);")
        time.sleep(6)  # esperar que cargue la tabla
    except:
        print(f"❌ No se pudo hacer click en la página {pagina}")
        continue

    # Tomar todas las filas de la tabla
    tabla = driver.find_element(By.ID, "tbPruebas")
    rows = tabla.find_elements(By.TAG_NAME, "tr")
    print(f"Página {pagina}: {len(rows)} registros")

    for i, row in enumerate(rows, start=1):
        print(f"\n🔎 Procesando fila {i}/{len(rows)}")
        cols = row.find_elements(By.TAG_NAME, "td")
        values = [c.text.strip() for c in cols[:-1]]  # columnas visibles
        # Botón lupa

        try:
            lupa = cols[-1].find_element(By.CSS_SELECTOR, ".ico.fa-search-plus.puntero")
            lupa.click()
            time.sleep(5)
        except:
            print("❌ No se encontró la lupa.")
            data.append(values + ["SIN DETALLE"])
            continue

        # Esperar popup
        try:
            popup = wait.until(
                EC.visibility_of_element_located((By.ID, "PopUpDetalleAnalisis"))
            )
            time.sleep(1)

            popup_html = popup.get_attribute("innerHTML")
            popup_soup = BeautifulSoup(popup_html, "html.parser")

            # Extraer campos específicos
            analisis = popup_soup.find(id="detalle_analisisclinico").text.strip()
            preparacion = popup_soup.find(id="detalle_preparacion").text.strip()
            muestra = popup_soup.find(id="detalle_muestra").text.strip()
            tiempo = popup_soup.find(id="detalle_tiempoRespuesta").text.strip()
            informacion = popup_soup.find(id="detalle_informacion").text.strip()
            pruebas = popup_soup.find(id="detalle_pruebas").text.strip() if popup_soup.find(id="detalle_pruebas") else ""

            # Combinar en lista
            detalle = [analisis, preparacion, muestra, tiempo, informacion, pruebas]
        except:
            print("❌ Popup no apareció.")
            detalle = "SIN DETALLE"

        # Cerrar popup (botón X)
        try:
            cerrar_btn = driver.find_element(
                By.CSS_SELECTOR,
                "#PopUpDetalleAnalisis .cerrarPopUp"
            )
            cerrar_btn.click()
            time.sleep(0.5)  # esperar que cierre

        except:
            driver.execute_script("document.getElementById('PopUpDetalleAnalisis').style.display='none';")

        data.append(values + detalle)

    


    # -------------------------------------------------------
    # 5) GUARDAR RESULTADOS
    # -------------------------------------------------------

    columnas = [f"col_{i}" for i in range(len(values))] + [
        "analisis", "preparacion", "muestra", "tiempo_respuesta", "informacion", "pruebas"
    ]

    #Ante caidas de la pagina se opto por guardar de forma incremetal el dataset para al final, utilizar el ultimo

    df = pd.DataFrame(data, columns=columnas)
    df.to_csv(f"precisa_muestras_{pagina}.csv", index=False, encoding="utf-8")

    print("\n📄 Archivo generado: precisa_muestras.csv")
    #driver.quit()

    if (pagina)%5==0:
            boton_siguiente = driver.find_element(By.CSS_SELECTOR, 'span[onclick="mostrarPagina(-3);"]')
            boton_siguiente.click()


