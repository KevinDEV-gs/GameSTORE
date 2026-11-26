#//IMPORTA TUDO
from gamestore.storage import initialize_database
from gamestore.auth import setup_admin, login, register
from gamestore.user import user_menu
from gamestore.admin import admin_menu
from gamestore.utils import line, pause

#//MAIN
def main():
    initialize_database()
    setup_admin()

    while True:
        line()
        print("GAMESTORE - LOJA DE JOGOS")
        line()
        print("[1] Login")
        print("[2] Criar conta")
        print("[3] Sair")

        option = input("\nEscolha: ").strip()

        if option == "1":
            username = login()
            if username:
                from gamestore.storage import load_json, USERS_FILE
                users = load_json(USERS_FILE)
                if users[username]["role"] == "admin":
                    admin_menu()
                else:
                    user_menu(username)
                pause()
        elif option == "2":
            register()
            pause()
        elif option == "3":
            print("Obrigado por utilizar a GameStore!")
            break
        else:
            print("Opção inválida!")

#//Carrega a main
if __name__ == "__main__":
    main()
