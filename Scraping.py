import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

# Al ver que las reseñas (y el numero de paginas de las reseñas) no son constantes, 
# vamos a crear un diccionario que contenga como clave el mes y como valor el numero de paginas.
# Haciendolo asi es la forma mas simple que hemos encontrado para poder ir modificando el enlace y asi sacar las reseñas a un csv.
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

datos = [] # se guardarán todas las reseñas para luego para luego hacerlo dataframe

for mes, num_paginas in meses.items():
    for pagina in range(1, num_paginas + 1):

        url = f"https://isoto-mondragon.github.io/puzztime-resenas/meses/{mes}/pagina-{pagina}.html"

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        resenas = soup.find_all("article", class_="resena")

        print(f"Mes {mes} - Página {pagina}: {len(resenas)} reseñas")

        for resena in resenas:

            puntuacion = resena.select_one(".estrellas").get_text(strip=True) # puntuacion de la reseña

            fechas = resena.find_all("time")
            fecha_envio = fechas[0].get("datetime")
            fecha_actualizacion = fechas[1].get("datetime") if len(fechas) > 1 else ""

            parrafo = resena.select_one("p")  # comentarios que se han hecho los usuarios (o si no han hecho estara vacio)
            texto = parrafo.get_text(strip=True) if parrafo else ""

            registro = { # diccionario con la informacion organizada por reseña que se añadirá a la lista 'datos' (para luego hacerla dataframe)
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

        time.sleep(0.5) # pausa para no hacer demasiadas peticiones a la vez (no se puede hacer mas de 1 peticion por segundo)

df = pd.DataFrame(datos)

print("\nTOTAL DE RESEÑAS:", len(df))

print(df.head())

df.to_csv("reseñas_scrapping.csv", index=False)