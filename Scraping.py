import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

url = "https://isoto-mondragon.github.io/puzztime-resenas/meses/2026-01/pagina-1.html"


response = requests.get(url, timeout=10)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print(soup.title.get_text())

resenas = soup.find_all("article", class_="resena")

print("Número de reseñas:", len(resenas))

# Crear una lista para guardar todas las reseñas
datos = []

# Recorrer todas las reseñas de la página
for resena in resenas:

    # Extraer puntuación
    puntuacion = resena.select_one(".estrellas").get_text(strip=True)

    # Extraer fechas
    fechas = resena.find_all("time")
    fecha_envio = fechas[0].get("datetime")

    if len(fechas) > 1:
        fecha_actualizacion = fechas[1].get("datetime")
    else:
        fecha_actualizacion = ""

    # Extraer metadatos
    metadatos = resena.select("dl.metadatos dt, dl.metadatos dd")
    datos_metadatos = {}

    for i in range(0, len(metadatos), 2):
        campo = metadatos[i].get_text(strip=True)
        valor = metadatos[i+1].get_text(strip=True)
        datos_metadatos[campo] = valor

    # Extraer texto
    parrafo = resena.select_one("p")

    if parrafo:
        texto = parrafo.get_text(" ", strip=True)
    else:
        texto = ""

    # Guardar los datos de la reseña
    registro = {
        "puntuacion": puntuacion,
        "fecha_envio": fecha_envio,
        "fecha_actualizacion": fecha_actualizacion,
        "metadatos": datos_metadatos,
        "texto": texto
    }

    datos.append(registro)

print("Reseñas extraídas:", len(datos))


df = pd.DataFrame(datos)

print(df.head())