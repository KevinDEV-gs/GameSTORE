#//Exibe uma linha
def line():
    print("=" * 48)

#//Pausa a execução e faz pressionar enter
def pause():
    input("\nPressione ENTER para continuar...")

#//Formata o valor do dinheiro e na hora de entrar/sair da var (R$).
def money(value):
    return f"R$ {value:.2f}".replace(".", ",")

#//Solicita um número decimal ao usuário e retorna None caso o valor seja inválido.
def ask_float(message):
    try:
        return float(input(message).replace(",", "."))
    except ValueError:
        return None