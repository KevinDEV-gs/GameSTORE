
from gamestore.storage import load_json, GAMES_FILE, REVIEWS_FILE
from gamestore.utils import line, money

#//Busca um jogo pelo ID e retorna seus dados, caso seja encontrado.
def find_game(game_id):
    games = load_json(GAMES_FILE)
    return next((game for game in games if game["id"] == game_id), None)

#//Calcula o preço atual do jogo aplicando o desconto de uma promoção.
def game_price(game):
    discount = game.get("promotion", 0)
    return round(game["price"] * (1 - discount / 100), 2)

#//Calcula a média das notas recebidas por um jogo.
def average_rating(game_id):
    reviews = load_json(REVIEWS_FILE)
    ratings = [r["rating"] for r in reviews if r["game_id"] == game_id]
    return sum(ratings) / len(ratings) if ratings else 0

#//Exibe as informações de um jogo, incluindo gênero, nota, descrição e preço.
def show_game(game):
    print(f"\nID: {game['id']} | {game['title']}")
    print(f"Gênero: {game['genre']}")
    print(f"Nota: {average_rating(game['id']):.1f}/5")
    print(f"Descrição: {game['description']}")
    if game.get("promotion", 0):
        print(f"De: {money(game['price'])} | Promoção: {game['promotion']}% OFF")
    print(f"Preço: {money(game_price(game))}")
    print("-" * 48)

#//Carrega e exibe todos os jogos disponíveis no catálogo.
def show_catalog():
    games = load_json(GAMES_FILE)
    line()
    print("CATÁLOGO DE JOGOS")
    line()
    if not games:
        print("Nenhum jogo disponível.")
        return
    for game in games:
        show_game(game)

#//Permite pesquisar jogos pelo nome e exibe os resultados encontrados.
def search_games():
    games = load_json(GAMES_FILE)
    term = input("Digite o nome do jogo: ").strip().lower()
    if not term:
        print("Digite um termo para pesquisar!")
        return
    results = [g for g in games if term in g["title"].lower()]
    print("\nRESULTADOS:")
    if not results:
        print("Nenhum jogo encontrado.")
    for game in results:
        show_game(game)

#//Permite filtrar os jogos por gênero, faixa de preço ou promoção.
def filter_games():
    games = load_json(GAMES_FILE)
    if not games:
        print("Catálogo vazio!")
        return

    print("\n[1] Gênero")
    print("[2] Faixa de preço")
    print("[3] Em promoção")
    option = input("Escolha: ")

    if option == "1":
        genres = sorted(set(g["genre"] for g in games))
        print("Gêneros:", ", ".join(genres))
        selected = input("Digite o gênero: ").strip().lower()
        results = [g for g in games if g["genre"].lower() == selected]
    elif option == "2":
        try:
            minimum = float(input("Preço mínimo: R$ ").replace(",", "."))
            maximum = float(input("Preço máximo: R$ ").replace(",", "."))
        except ValueError:
            print("Preço inválido!")
            return
        if minimum < 0 or maximum < minimum:
            print("Faixa inválida!")
            return
        results = [g for g in games if minimum <= game_price(g) <= maximum]
    elif option == "3":
        results = [g for g in games if g.get("promotion", 0) > 0]
    else:
        print("Opção inválida!")
        return

    print("\nRESULTADOS:")
    if not results:
        print("Nenhum jogo encontrado.")
    for game in results:
        show_game(game)

#//Permite que o usuário avalie um jogo da própria biblioteca com nota e comentário.
def review_game(username):
    from gamestore.storage import load_json, save_json, USERS_FILE

    users = load_json(USERS_FILE)
    reviews = load_json(REVIEWS_FILE)
    library = users[username]["library"]

    if not library:
        print("Você precisa possuir jogos para avaliá-los.")
        return

    print("\nSEUS JOGOS:")
    for game_id in library:
        game = find_game(game_id)
        if game:
            print(f"[{game_id}] {game['title']}")

    try:
        game_id = int(input("ID do jogo para avaliar: "))
        rating = int(input("Nota de 1 a 5: "))
    except ValueError:
        print("Valor inválido!")
        return

    if game_id not in library or rating not in range(1, 6):
        print("Jogo ou nota inválidos!")
        return

    comment = input("Comentário: ").strip()
    existing = next(
        (r for r in reviews if r["username"] == username and r["game_id"] == game_id),
        None
    )
    if existing:
        existing.update({"rating": rating, "comment": comment})
    else:
        reviews.append({
            "username": username,
            "game_id": game_id,
            "rating": rating,
            "comment": comment
        })

    save_json(REVIEWS_FILE, reviews)
    print("Avaliação salva!")

#//Exibe as avaliações e comentários dos usuários sobre um jogo selecionado.
def show_reviews():
    reviews = load_json(REVIEWS_FILE)
    show_catalog()
    try:
        game_id = int(input("ID do jogo: "))
    except ValueError:
        print("ID inválido!")
        return

    game = find_game(game_id)
    if not game:
        print("Jogo não encontrado!")
        return

    selected = [r for r in reviews if r["game_id"] == game_id]
    print(f"\nAVALIAÇÕES - {game['title']}")
    if not selected:
        print("Esse jogo ainda não possui avaliações.")
        return
    print(f"Nota média: {average_rating(game_id):.1f}/5")
    for review in selected:
        print(f"\n{review['username']} - {review['rating']}/5")
        print(review["comment"])