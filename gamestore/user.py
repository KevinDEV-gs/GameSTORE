from gamestore.storage import load_json, save_json, USERS_FILE, PURCHASES_FILE
from gamestore.catalog import (
    show_catalog, search_games, filter_games,
    review_game, show_reviews, find_game
)
from gamestore.cart import cart_menu
from gamestore.auth import change_password
from gamestore.utils import line, pause, money

#//Exibe todos os jogos que o usuário possui em sua biblioteca.
def show_library(username):
    users = load_json(USERS_FILE)
    library = users[username]["library"]
    line()
    print("MINHA BIBLIOTECA")
    line()
    if not library:
        print("Sua biblioteca está vazia!")
        return
    for game_id in library:
        game = find_game(game_id)
        if game:
            print(f"[{game_id}] {game['title']}")

#//Exibe o saldo do usuário e permite adicionar créditos à carteira.
def wallet(username):
    users = load_json(USERS_FILE)
    print(f"Saldo atual: {money(users[username]['balance'])}")
    print("[1] Adicionar créditos")
    print("[2] Voltar")
    if input("Escolha: ") != "1":
        return
    try:
        amount = float(input("Valor: R$ ").replace(",", "."))
    except ValueError:
        print("Valor inválido!")
        return
    if not 0 < amount <= 10000:
        print("Valor fora do limite!")
        return
    users[username]["balance"] = round(users[username]["balance"] + amount, 2)
    save_json(USERS_FILE, users)
    print("Créditos adicionados (simulação; sem pagamento real).")

#//Busca e exibe o histórico de compras realizadas pelo usuário.
def purchase_history(username):
    purchases = load_json(PURCHASES_FILE)
    history = [p for p in purchases if p["username"] == username]
    line()
    print("HISTÓRICO DE COMPRAS")
    line()
    if not history:
        print("Nenhuma compra realizada.")
        return
    for purchase in history:
        print(f"\nPedido: {purchase.get('order_id', '-')}")
        print(f"Jogo: {purchase['game_title']}")
        print(f"Valor: {money(purchase.get('final_price', purchase.get('price', 0)))}")
        print(f"Data: {purchase.get('date', 'Não registrada')}")

#//Exibe as informações da conta, incluindo saldo, jogos, carrinho e tipo de usuário.
def profile(username):
    users = load_json(USERS_FILE)
    account = users[username]
    line()
    print("MEU PERFIL")
    line()
    print(f"Usuário: {username}")
    print(f"Saldo: {money(account['balance'])}")
    print(f"Jogos: {len(account['library'])}")
    print(f"Itens no carrinho: {len(account['cart'])}")
    print(f"Tipo: {account['role']}")

#//Controla o menu principal do usuário e direciona para as funcionalidades escolhidas.
def user_menu(username):
    while True:
        users = load_json(USERS_FILE)
        account = users[username]
        line()
        print(f"GAMESTORE | Olá, {username}")
        print(f"Saldo: {money(account['balance'])} | Carrinho: {len(account['cart'])} item(ns)")
        line()
        print("[1] Catálogo")
        print("[2] Pesquisar jogo")
        print("[3] Filtrar jogos")
        print("[4] Meu carrinho")
        print("[5] Minha biblioteca")
        print("[6] Avaliar jogo")
        print("[7] Ver avaliações")
        print("[8] Minha carteira")
        print("[9] Histórico de compras")
        print("[10] Meu perfil")
        print("[11] Alterar senha")
        print("[12] Sair da conta")
        option = input("\nEscolha: ")

        if option == "1":
            show_catalog()
        elif option == "2":
            search_games()
        elif option == "3":
            filter_games()
        elif option == "4":
            cart_menu(username)
        elif option == "5":
            show_library(username)
        elif option == "6":
            review_game(username)
        elif option == "7":
            show_reviews()
        elif option == "8":
            wallet(username)
        elif option == "9":
            purchase_history(username)
        elif option == "10":
            profile(username)
        elif option == "11":
            change_password(username)
        elif option == "12":
            print("Você saiu da conta.")
            break
        else:
            print("Opção inválida!")
        pause()