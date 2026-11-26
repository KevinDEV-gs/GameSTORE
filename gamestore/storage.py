import json
import os

#//Define a pasta e os caminhos dos arquivos JSON utilizados pelo sistema.
DATABASE = "database"
USERS_FILE = f"{DATABASE}/users.json"
GAMES_FILE = f"{DATABASE}/games.json"
PURCHASES_FILE = f"{DATABASE}/purchases.json"
REVIEWS_FILE = f"{DATABASE}/reviews.json"
COUPONS_FILE = f"{DATABASE}/coupons.json"

#//Salva dados em um arquivo JSON, utilizando um arquivo temporário para evitar corrupção.
def save_json(file, data):
    temp_file = file + ".tmp"
    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    os.replace(temp_file, file)

#//Carrega e retorna os dados armazenados em um arquivo JSON.
def load_json(file):
    with open(file, "r", encoding="utf-8") as f:
        return json.load(f)

#//Cria o banco de dados, os arquivos JSON e os dados iniciais do sistema.
def initialize_database():
    #//Cria a pasta do banco de dados caso ela ainda não exista.
    os.makedirs(DATABASE, exist_ok=True)

    #//Define os dados padrão de cada arquivo JSON.
    defaults = {
        USERS_FILE: {},
        GAMES_FILE: [
            {"id": 1, "title": "Minecraft", "genre": "Sandbox",
             "description": "Explore mundos e construa o que imaginar.",
             "price": 79.90, "promotion": 0},
            {"id": 2, "title": "Stardew Valley", "genre": "Simulação",
             "description": "Construa sua própria fazenda.",
             "price": 24.99, "promotion": 0},
            {"id": 3, "title": "Terraria", "genre": "Aventura",
             "description": "Explore, construa e enfrente monstros.",
             "price": 32.90, "promotion": 10},
            {"id": 4, "title": "Hollow Knight", "genre": "Metroidvania",
             "description": "Explore um reino subterrâneo misterioso.",
             "price": 46.99, "promotion": 0},
            {"id": 5, "title": "The Witcher 3", "genre": "RPG",
             "description": "Uma aventura em um mundo fantástico.",
             "price": 99.90, "promotion": 25}
        ],
        PURCHASES_FILE: [],
        REVIEWS_FILE: [],
        COUPONS_FILE: [
            {"code": "GAME10", "discount": 10, "min_total": 0, "active": True},
            {"code": "GAME20", "discount": 20, "min_total": 100, "active": True}
        ]
    }

    #//Cria os arquivos JSON com os dados padrão, caso ainda não tenha.
    for path, default in defaults.items():
        if not os.path.exists(path):
            save_json(path, default)

    #//Compatibilidade com contas criadas em versões anteriores.
    #//Adiciona campos que possam estar faltando nos dados dos usuários.
    users = load_json(USERS_FILE)
    changed = False
    for account in users.values():
        if "cart" not in account:
            account["cart"] = []
            changed = True
        if "library" not in account:
            account["library"] = []
            changed = True
        if "balance" not in account:
            account["balance"] = 0.0
            changed = True
    if changed:
        save_json(USERS_FILE, users)

    #//Verifica se todos os jogos possuem o campo de promoção.
    #//Adiciona promoção zero aos jogos que não possuem esse campo.
    games = load_json(GAMES_FILE)
    changed = False
    for game in games:
        if "promotion" not in game:
            game["promotion"] = 0
            changed = True
    if changed:
        save_json(GAMES_FILE, games)