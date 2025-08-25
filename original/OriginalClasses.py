import datetime

class Cliente:
    def __init__(self, nome, cpf):
        self.nome = nome
        self.cpf = cpf
        self.contas = []

    def __str__(self):
        return f"{self.nome} - CPF: {self.cpf}"


class Conta:
    def __init__(self, numero, cliente, saldo=0.0):
        self.numero = numero
        self.cliente = cliente
        self.saldo = saldo
        self.historico = []

    def depositar(self, valor):
        if valor <= 0:
            print("❌ Valor inválido para depósito.")
            return False
        self.saldo += valor
        self.historico.append(
            (datetime.datetime.now(), f"Depósito de R$ {valor:.2f}")
        )
        print(f"✅ Depósito de R$ {valor:.2f} realizado com sucesso!")
        return True

    def sacar(self, valor):
        if valor <= 0:
            print("❌ Valor inválido para saque.")
            return False
        if valor > self.saldo:
            print("❌ Saldo insuficiente.")
            return False
        self.saldo -= valor
        self.historico.append(
            (datetime.datetime.now(), f"Saque de R$ {valor:.2f}")
        )
        print(f"✅ Saque de R$ {valor:.2f} realizado com sucesso!")
        return True

    def transferir(self, destino, valor):
        if self.sacar(valor):
            destino.depositar(valor)
            self.historico.append(
                (datetime.datetime.now(), f"Transferência de R$ {valor:.2f} para conta {destino.numero}")
            )
            destino.historico.append(
                (datetime.datetime.now(), f"Transferência recebida de R$ {valor:.2f} da conta {self.numero}")
            )
            return True
        return False

    def __str__(self):
        return f"Conta {self.numero} - Titular: {self.cliente.nome} - Saldo: R$ {self.saldo:.2f}"


class Banco:
    def __init__(self):
        self.clientes = []
        self.contas = []

    def criar_dados_mock(self):
        """Popula dados fictícios para teste"""
        c1 = Cliente("Ana Silva", "11111111111")
        c2 = Cliente("Carlos Souza", "22222222222")
        c3 = Cliente("Mariana Costa", "33333333333")

        conta1 = Conta(1001, c1, 1000)
        conta2 = Conta(1002, c2, 500)
        conta3 = Conta(1003, c3, 2000)

        c1.contas.append(conta1)
        c2.contas.append(conta2)
        c3.contas.append(conta3)

        self.clientes.extend([c1, c2, c3])
        self.contas.extend([conta1, conta2, conta3])

    def listar_clientes(self):
        print("\n--- Lista de Clientes ---")
        for cliente in self.clientes:
            print(cliente)

    def listar_contas(self):
        print("\n--- Lista de Contas ---")
        for conta in self.contas:
            print(conta)

    def buscar_conta(self, numero):
        for conta in self.contas:
            if conta.numero == numero:
                return conta
        return None


def menu():
    banco = Banco()
    banco.criar_dados_mock()

    while True:
        print("\n===== MENU BANCÁRIO =====")
        print("1. Listar clientes")
        print("2. Listar contas")
        print("3. Depositar")
        print("4. Sacar")
        print("5. Transferir")
        print("6. Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            banco.listar_clientes()
        elif opcao == "2":
            banco.listar_contas()
        elif opcao == "3":
            numero = int(input("Número da conta: "))
            valor = float(input("Valor do depósito: "))
            conta = banco.buscar_conta(numero)
            if conta:
                conta.depositar(valor)
            else:
                print("❌ Conta não encontrada.")
        elif opcao == "4":
            numero = int(input("Número da conta: "))
            valor = float(input("Valor do saque: "))
            conta = banco.buscar_conta(numero)
            if conta:
                conta.sacar(valor)
            else:
                print("❌ Conta não encontrada.")
        elif opcao == "5":
            origem_num = int(input("Conta de origem: "))
            destino_num = int(input("Conta de destino: "))
            valor = float(input("Valor da transferência: "))
            origem = banco.buscar_conta(origem_num)
            destino = banco.buscar_conta(destino_num)
            if origem and destino:
                origem.transferir(destino, valor)
            else:
                print("❌ Conta de origem ou destino não encontrada.")
        elif opcao == "6":
            print("🏦 Saindo do sistema bancário...")
            break
        else:
            print("❌ Opção inválida.")


if __name__ == "__main__":
    menu()