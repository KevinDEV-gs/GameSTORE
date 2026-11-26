
import uuid
from datetime import datetime
from gamestore.storage import (
    load_json, save_json, USERS_FILE, GAMES_FILE,
    PURCHASES_FILE, COUPONS_FILE
)
from gamestore.catalog import find_game, game_price, show_catalog
from gamestore.utils import line, money

#//Calcula o preço original e o preço com promoções de todos os jogos do carrinho.
def cart_total(cart):
    original = subtotal = 0
    for game_id in cart:
        game = find_game(game_id)
        if game:
            original += game["price"]
            subtotal += game_price(game)
    return round(original, 2), round(subtotal, 2)

#//Exibe os jogos adicionados ao carrinho e mostra os valores da compra.
def show_cart(username):
    users = load_json(USERS_FILE)
    cart = users[username]["cart"]
    line()
    print("MEU CARRINHO")
    line()
    if not cart:
        print("Seu carrinho está vazio.")
        return
    for index, game_id in enumerate(cart, 1):
        game = find_game(game_id)
        if game:
            print(f"{index}. {game['title']} - {money(game_price(game))}")
    original, subtotal = cart_total(cart)
    print("-" * 48)
    print(f"Subtotal original: {money(original)}")
    print(f"Total com promoções: {money(subtotal)}")

#//Permite escolher um jogo do catálogo e adicioná-lo ao carrinho.
def add_to_cart(username):
    users = load_json(USERS_FILE)
    show_catalog()
    try:
        game_id = int(input("\nID do jogo para adicionar: "))
    except ValueError:
        print("ID inválido!")
        return

    game = find_game(game_id)
    account = users[username]
    if not game:
        print("Jogo não encontrado!")
    elif game_id in account["library"]:
        print("Você já possui esse jogo!")
    elif game_id in account["cart"]:
        print("Esse jogo já está no carrinho!")
    else:
        account["cart"].append(game_id)
        save_json(USERS_FILE, users)
        print(f"{game['title']} adicionado ao carrinho!")

#//Permite selecionar e remover um jogo que está no carrinho.
def remove_from_cart(username):
    users = load_json(USERS_FILE)
    cart = users[username]["cart"]
    if not cart:
        print("Carrinho vazio!")
        return

    show_cart(username)
    try:
        position = int(input("Número do item para remover: "))
    except ValueError:
        print("Número inválido!")
        return

    if not 1 <= position <= len(cart):
        print("Item não encontrado!")
        return

    removed_id = cart.pop(position - 1)
    save_json(USERS_FILE, users)
    game = find_game(removed_id)
    print(f"{game['title'] if game else 'Jogo'} removido!")

#//Procura um cupom pelo código e verifica se ele está ativo.
def find_coupon(code):
    coupons = load_json(COUPONS_FILE)
    return next(
        (c for c in coupons if c["code"] == code.upper() and c["active"]),
        None
    )

#//Finaliza a compra, aplica cupons, verifica o saldo e registra os jogos adquiridos.
def checkout(username):
    users = load_json(USERS_FILE)
    purchases = load_json(PURCHASES_FILE)
    account = users[username]
    cart = account["cart"]

    if not cart:
        print("Carrinho vazio!")
        return

    original, subtotal = cart_total(cart)
    print(f"Preço original: {money(original)}")
    print(f"Preço com promoções: {money(subtotal)}")

    code = input("Cupom (ENTER para não usar): ").strip().upper()
    discount = 0
    coupon = None

    if code:
        coupon = find_coupon(code)
        if not coupon:
            print("Cupom inválido ou inativo!")
            return
        if subtotal < coupon["min_total"]:
            print(f"Compra mínima: {money(coupon['min_total'])}")
            return
        discount = round(subtotal * coupon["discount"] / 100, 2)

    total = round(subtotal - discount, 2)
    print(f"Desconto do cupom: {money(discount)}")
    print(f"TOTAL: {money(total)}")
    print(f"Saldo: {money(account['balance'])}")

    if account["balance"] < total:
        print("Saldo insuficiente! Adicione créditos à carteira.")
        return
    if input("Confirmar pagamento? (s/n): ").lower() != "s":
        print("Compra cancelada.")
        return

    order_id = str(uuid.uuid4())[:8]
    #//O desconto do cupom é rateado entre os jogos para o histórico.
    coupon_rate = discount / subtotal if subtotal else 0

    for game_id in list(cart):
        game = find_game(game_id)
        if not game:
            continue
        final_price = round(game_price(game) * (1 - coupon_rate), 2)
        account["library"].append(game_id)
        purchases.append({
            "order_id": order_id,
            "username": username,
            "game_id": game_id,
            "game_title": game["title"],
            "original_price": game["price"],
            "final_price": final_price,
            "coupon": code if coupon else None,
            "date": datetime.now().isoformat(timespec="seconds")
        })

    account["balance"] = round(account["balance"] - total, 2)
    account["cart"] = []
    save_json(USERS_FILE, users)
    save_json(PURCHASES_FILE, purchases)
    print(f"Compra realizada! Pedido: {order_id}")
    print(f"Total pago: {money(total)}")
    print("Jogos adicionados à biblioteca!")

#//Exibe o menu do carrinho e permite adicionar, remover ou finalizar compras.
def cart_menu(username):
    while True:
        line()
        print("CARRINHO DE COMPRAS")
        line()
        show_cart(username)
        print("\n[1] Adicionar jogo")
        print("[2] Remover jogo")
        print("[3] Finalizar compra")
        print("[4] Voltar")
        option = input("Escolha: ")

        if option == "1":
            add_to_cart(username)
        elif option == "2":
            remove_from_cart(username)
        elif option == "3":
            checkout(username)
        elif option == "4":
            break
        else:
            print("Opção inválida!")