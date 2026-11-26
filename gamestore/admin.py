from gamestore.storage import (
    load_json, save_json, USERS_FILE, GAMES_FILE, COUPONS_FILE
)
from gamestore.catalog import show_catalog
from gamestore.utils import line, pause, money

#//Adiciona jogo/preço/genero etc
def add_game():
    games = load_json(GAMES_FILE)
    title = input("Nome: ").strip()
    genre = input("Gênero: ").strip()
    description = input("Descrição: ").strip()
    try:
        price = float(input("Preço: R$ ").replace(",", "."))
    except ValueError:
        print("Preço inválido!")
        return
    if not title or not genre or not description or price <= 0:
        print("Dados inválidos!")
        return

    new_id = max((g["id"] for g in games), default=0) + 1
    games.append({
        "id": new_id, "title": title, "genre": genre,
        "description": description, "price": round(price, 2),
        "promotion": 0
    })
    save_json(GAMES_FILE, games)
    print("Jogo cadastrado!")

#//Remove o jogo do json
def remove_game():
    games = load_json(GAMES_FILE)
    users = load_json(USERS_FILE)
    show_catalog()
    try:
        game_id = int(input("ID para remover: "))
    except ValueError:
        print("ID inválido!")
        return
    #//Nao achou o jogo na biblioteca (verifica por id/nome no json) 
    game = next((g for g in games if g["id"] == game_id), None)
    if not game:
        print("Jogo não encontrado!")
        return
    if any(game_id in u["library"] for u in users.values()):
        print("Um usuário possui esse jogo. Remoção bloqueada.")
        return

    for account in users.values():
        if game_id in account["cart"]:
            account["cart"].remove(game_id)
    games.remove(game)
    save_json(GAMES_FILE, games)
    save_json(USERS_FILE, users)
    print("Jogo removido!")

#//Muda o preço do jogo
def edit_price():
    games = load_json(GAMES_FILE)
    show_catalog()
    try:
        game_id = int(input("ID: "))
        price = float(input("Novo preço: R$ ").replace(",", "."))
    except ValueError:
        print("Dados inválidos!")
        return
    game = next((g for g in games if g["id"] == game_id), None)
    if not game or price <= 0:
        print("Jogo ou preço inválido!")
        return
    game["price"] = round(price, 2)
    save_json(GAMES_FILE, games)
    print("Preço alterado!")

#//Muda a promoçao, com limite ate 90%
def edit_promotion():
    games = load_json(GAMES_FILE)
    show_catalog()
    try:
        game_id = int(input("ID do jogo: "))
        discount = int(input("Desconto (0 a 90%): "))
    except ValueError:
        print("Dados inválidos!")
        return
    #pode ser melhorado?
    game = next((g for g in games if g["id"] == game_id), None)
    if not game or not 0 <= discount <= 90:
        print("Jogo ou desconto inválido!")
        return
    game["promotion"] = discount
    save_json(GAMES_FILE, games)
    print("Promoção atualizada!")

#//Cria o cupom
def create_coupon():
    coupons = load_json(COUPONS_FILE)
    code = input("Código do cupom: ").strip().upper()
    if not code or any(c["code"] == code for c in coupons):
        print("Código inválido ou já utilizado!")
        return
    try:
        discount = int(input("Desconto percentual: "))
        minimum = float(input("Compra mínima: R$ ").replace(",", "."))
    except ValueError:
        print("Dados inválidos!")
        return
    if not 1 <= discount <= 90 or minimum < 0:
        print("Desconto ou valor mínimo inválido!")
        return
    coupons.append({
        "code": code, "discount": discount,
        "min_total": round(minimum, 2), "active": True
    })
    save_json(COUPONS_FILE, coupons)
    print("Cupom criado!")

#//Carrega a lista de usuarios no json na database
def list_users():
    users = load_json(USERS_FILE)
    line()
    print("USUÁRIOS CADASTRADOS")
    line()
    for username, account in users.items():
        print(f"\n{username} | {account['role']}")
        print(f"Saldo: {money(account['balance'])}")
        print(f"Jogos: {len(account['library'])}")

#//Menu geral do ADM
def admin_menu():
    while True:
        line()
        print("PAINEL ADMINISTRATIVO")
        line()
        print("[1] Adicionar jogo")
        print("[2] Remover jogo")
        print("[3] Alterar preço")
        print("[4] Criar promoção")
        print("[5] Criar cupom")
        print("[6] Listar usuários")
        print("[7] Voltar")
        option = input("Escolha: ")

        if option == "1":
            add_game()
        elif option == "2":
            remove_game()
        elif option == "3":
            edit_price()
        elif option == "4":
            edit_promotion()
        elif option == "5":
            create_coupon()
        elif option == "6":
            list_users()
        elif option == "7":
            break
        else:
            print("Opção inválida!")
        pause()
