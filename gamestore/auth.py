import hashlib
import secrets
from gamestore.storage import load_json, save_json, USERS_FILE

#//Gera o hash da senha usando SHA-256 e um salt para aumentar a segurança.
def password_hash(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), 200000
    ).hex()

#//Realiza o cadastro de um novo usuário, verificando os dados e salvando a conta.
def register():
    users = load_json(USERS_FILE)
    print("\nCRIAR CONTA")
    username = input("Usuário: ").strip().lower()

    if not username:
        print("Nome inválido!")
        return
    if username in users:
        print("Usuário já cadastrado!")
        return

    password = input("Senha (mínimo 4 caracteres): ")
    if len(password) < 4:
        print("Senha muito curta!")
        return

    salt = secrets.token_hex(16)
    users[username] = {
        "password_hash": password_hash(password, salt),
        "salt": salt,
        "role": "user",
        "balance": 0.0,
        "library": [],
        "cart": []
    }
    save_json(USERS_FILE, users)
    print("Conta criada com sucesso!")

#//Realiza o login, verificando se o usuário e a senha estão corretos.
def login():
    users = load_json(USERS_FILE)
    print("\nLOGIN")
    username = input("Usuário: ").strip().lower()
    password = input("Senha: ")
    if username not in users:
        print("Usuário não encontrado!")
        return None
    account = users[username]
    if password_hash(password, account["salt"]) != account["password_hash"]:
        print("Senha incorreta!")
        return None
    print(f"\nBem-vindo, {username}!")
    return username

#//Permite alterar a senha após confirmar a senha atual e validar a nova senha.
def change_password(username):
    users = load_json(USERS_FILE)
    account = users[username]

    current = input("Senha atual: ")
    if password_hash(current, account["salt"]) != account["password_hash"]:
        print("Senha atual incorreta!")
        return
    new_password = input("Nova senha: ")
    if len(new_password) < 4:
        print("A senha precisa ter pelo menos 4 caracteres!")
        return
    if input("Confirme a nova senha: ") != new_password:
        print("As senhas não correspondem!")
        return
    salt = secrets.token_hex(16)
    account["salt"] = salt
    account["password_hash"] = password_hash(new_password, salt)
    save_json(USERS_FILE, users)
    print("Senha alterada com sucesso!")


#//Cria a primeira conta de administrador, caso ainda não exista uma.
def setup_admin():
    users = load_json(USERS_FILE)
    if any(account["role"] == "admin" for account in users.values()):
        return

    print("\nCONFIGURAÇÃO INICIAL")
    print("Crie a primeira conta de administrador.")
    while True:
        username = input("Usuário administrador: ").strip().lower()
        if not username or username in users:
            print("Nome inválido ou já utilizado!")
            continue

        password = input("Senha (mínimo 4 caracteres): ")
        if len(password) < 4:
            print("Senha muito curta!")
            continue

        salt = secrets.token_hex(16)
        users[username] = {
            "password_hash": password_hash(password, salt),
            "salt": salt,
            "role": "admin",
            "balance": 0.0,
            "library": [],
            "cart": []
        }
        save_json(USERS_FILE, users)
        print("Administrador criado!")
        break