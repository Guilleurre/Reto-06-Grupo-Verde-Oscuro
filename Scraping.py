import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
 #vamos a crear un diccionario que contenga como clave el mes y como valor el numero de paginas para poder ir modificando el enlace con un bucle for
meses = {
    "2025-06": 1,
    "2025-11": 1,
    "2025-12": 1,
    "2026-01": 46,
    "2026-02": 38,
    "2026-03": 43,
    "2026-04": 46,
    "2026-05": 51,
    "2026-06": 85,
    "2026-07": 64,
    "2026-08": 36,
    "2026-09": 9
}

datos = []

for mes, num_paginas in meses.items():
    for pagina in range(1, num_paginas + 1):

        url = f"https://isoto-mondragon.github.io/puzztime-resenas/meses/{mes}/pagina-{pagina}.html"

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        resenas = soup.find_all("article", class_="resena")

        print(f"Mes {mes} - Página {pagina}: {len(resenas)} reseñas")

        for resena in resenas:

            puntuacion = resena.select_one(".estrellas").get_text(strip=True)

            fechas = resena.find_all("time")
            fecha_envio = fechas[0].get("datetime")
            fecha_actualizacion = fechas[1].get("datetime") if len(fechas) > 1 else ""

            parrafo = resena.select_one("p")
            texto = parrafo.get_text(strip=True) if parrafo else ""

            registro = {
                "mes": mes,
                "puntuacion": puntuacion,
                "fecha_envio": fecha_envio,
                "fecha_actualizacion": fecha_actualizacion,
                "texto": texto
            }

            claves = resena.select("dl.metadatos dt")
            valores = resena.select("dl.metadatos dd")

            for i in range(len(claves)):
                registro[claves[i].get_text(strip=True)] = valores[i].get_text(strip=True)

            datos.append(registro)

        time.sleep(0.5)

df = pd.DataFrame(datos)

print("\nTOTAL DE RESEÑAS:", len(df))

print(df.head())

df.to_csv("reseñas_scrapping.csv", index=False)