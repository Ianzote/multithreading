"""Web scraper multithreading: filmes mais bem avaliados.

Coleta título, sinopse e nota de páginas de filmes usando um pool de
threads (ThreadPoolExecutor), respeitando um limite de requisições
simultâneas, e salva o resultado em movies.csv.
Compara o tempo sequencial x multithreading.
"""
import csv
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ebac-scraper/1.0)"}
MAX_WORKERS = 5  # limite de requisições simultâneas (rate limit)


def buscar_filme(url: str) -> dict:
    resposta = requests.get(url, headers=HEADERS, timeout=15)
    resposta.raise_for_status()
    sopa = BeautifulSoup(resposta.text, "html.parser")

    titulo = sopa.select_one("meta[property='og:title']")
    sinopse = sopa.select_one("meta[name='description']")
    nota = sopa.select_one("meta[name='twitter:data2']")

    return {
        "titulo": titulo["content"].split(" (")[0] if titulo else "",
        "sinopse": sinopse["content"] if sinopse else "",
        "nota": nota["content"].split(" ")[0] if nota else "",
        "url": url,
    }


def coletar(urls, multithreading=True):
    if not multithreading:
        return [buscar_filme(u) for u in urls]
    filmes = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futuros = {pool.submit(buscar_filme, u): u for u in urls}
        for futuro in as_completed(futuros):
            try:
                filmes.append(futuro.result())
            except requests.RequestException as erro:
                print(f"Falha em {futuros[futuro]}: {erro}")
    return filmes


if __name__ == "__main__":
    # Top filmes do Letterboxd (páginas individuais)
    urls = [
        "https://letterboxd.com/film/the-shawshank-redemption/",
        "https://letterboxd.com/film/the-godfather/",
        "https://letterboxd.com/film/the-dark-knight/",
        "https://letterboxd.com/film/the-godfather-part-ii/",
        "https://letterboxd.com/film/12-angry-men/",
        "https://letterboxd.com/film/schindlers-list/",
        "https://letterboxd.com/film/the-lord-of-the-rings-the-return-of-the-king/",
        "https://letterboxd.com/film/pulp-fiction/",
        "https://letterboxd.com/film/the-lord-of-the-rings-the-fellowship-of-the-ring/",
        "https://letterboxd.com/film/the-good-the-bad-and-the-ugly/",
    ]

    inicio = time.time()
    coletar(urls, multithreading=False)
    tempo_sequencial = time.time() - inicio

    inicio = time.time()
    filmes = coletar(urls, multithreading=True)
    tempo_threads = time.time() - inicio

    filmes.sort(key=lambda f: f["nota"], reverse=True)
    with open("movies.csv", "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=["titulo", "sinopse", "nota", "url"])
        escritor.writeheader()
        escritor.writerows(filmes)

    print(f"{len(filmes)} filmes salvos em movies.csv")
    print(f"Sequencial: {tempo_sequencial:.2f}s | Multithreading: {tempo_threads:.2f}s")
