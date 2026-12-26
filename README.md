# Multithreading — Web Scraper de Filmes

Scraper que coleta título, sinopse e nota dos filmes mais bem avaliados
do Letterboxd usando `ThreadPoolExecutor`, e salva o resultado em `movies.csv`.

## Como rodar

```bash
pip install -r requirements.txt
python main.py
```

O script compara o tempo de execução sequencial com o multithreading
e imprime os dois tempos no terminal.

Autor: Ian Evangelista
