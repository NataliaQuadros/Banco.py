from __future__ import annotations
from dataclasses import dataclass, field
from typing import Protocol, List, Dict, Optional, Tuple
from datetime import datetime

@dataclass
class Cliente:
    nome: str
    cpf: str
    contas: List["Conta"] = field(default_factory=list)


@dataclass
class HistoricoItem:
    data_hora: datetime
    descricao: str


@dataclass
class Conta:
    numero: int
    cliente: Cliente
    saldo: float = 0.0
    historico: List[HistoricoItem] = field(default_factory=list)

    def registrar(self, descricao: str) -> None:
        self.historico.append(HistoricoItem(datetime.now(), descricao))


class IContaRepository(Protocol):
    def adicionar(self, conta: Conta) -> None: ...
    def buscar_por_numero(self, numero: int) -> Optional[Conta]: ...
    def todas(self) -> List[Conta]: ...

class IClienteRepository(Protocol):
    def adicionar(self, cliente: Cliente) -> None: ...
    def buscar_por_cpf(self, cpf: str) -> Optional[Cliente]: ...
    def todos(self) -> List[Cliente]: ...




class ContaRepositoryMem(IContaRepository):
    def __init__(self) -> None:
        self._contas: Dict[int, Conta] = {}

    def adicionar(self, conta: Conta) -> None:
        self._contas[conta.numero] = conta

    def buscar_por_numero(self, numero: int) -> Optional[Conta]:
        return self._contas.get(numero)

    def todas(self) -> List[Conta]:
        return list(self._contas.values())


class ClienteRepositoryMem(IClienteRepository):
    def __init__(self) -> None:
        self._clientes: Dict[str, Cliente] = {}

    def adicionar(self, cliente: Cliente) -> None:
        self._clientes[cliente.cpf] = cliente

    def buscar_por_cpf(self, cpf: str) -> Optional[Cliente]:
        return self._clientes.get(cpf)

    def todos(self) -> List[Cliente]:
        return list(self._clientes.values())




class ContaService:
    def __init__(self, contas: IContaRepository) -> None:
        self.contas = contas

    def depositar(self, numero: int, valor: float) -> Tuple[bool, str]:
        conta = self.contas.buscar_por_numero(numero)
        if not conta:
            return False, "Conta inexistente."
        if valor <= 0:
            return False, "Valor inválido para depósito."
        conta.saldo += valor
        conta.registrar(f"Depósito de R$ {valor:.2f}")
        return True, "Depósito realizado."

    def sacar(self, numero: int, valor: float) -> Tuple[bool, str]:
        conta = self.contas.buscar_por_numero(numero)
        if not conta:
            return False, "Conta inexistente."
        if valor <= 0:
            return False, "Valor inválido para saque."
        if valor > conta.saldo:
            return False, "Saldo insuficiente."
        conta.saldo -= valor
        conta.registrar(f"Saque de R$ {valor:.2f}")
        return True, "Saque realizado."

    def transferir(self, origem_num: int, destino_num: int, valor: float) -> Tuple[bool, str]:
        if origem_num == destino_num:
            return False, "Contas de origem e destino devem ser diferentes."
        ok, msg = self.sacar(origem_num, valor)
        if not ok:
            return False, msg
        ok2, msg2 = self.depositar(destino_num, valor)
        if not ok2:
            self.depositar(origem_num, valor)
            return False, msg2
        origem = self.contas.buscar_por_numero(origem_num)
        destino = self.contas.buscar_por_numero(destino_num)
        if origem and destino:
            origem.registrar(f"Transferência de R$ {valor:.2f} para conta {destino.numero}")
            destino.registrar(f"Transferência recebida de R$ {valor:.2f} da conta {origem.numero}")
        return True, "Transferência realizada."

    def listar_contas(self) -> List[Conta]:
        return self.contas.todas()


class ClienteService:
    def __init__(self, clientes: IClienteRepository, contas: IContaRepository) -> None:
        self.clientes = clientes
        self.contas = contas

    def criar_cliente(self, nome: str, cpf: str) -> Tuple[bool, str]:
        if not cpf.isdigit() or len(cpf) != 11:
            return False, "CPF deve conter 11 dígitos numéricos."
        if self.clientes.buscar_por_cpf(cpf):
            return False, "CPF já cadastrado."
        self.clientes.adicionar(Cliente(nome=nome, cpf=cpf))
        return True, "Cliente criado."

    def criar_conta(self, cpf: str, numero: int, saldo_inicial: float = 0.0) -> Tuple[bool, str]:
        cliente = self.clientes.buscar_por_cpf(cpf)
        if not cliente:
            return False, "Cliente inexistente."
        if self.contas.buscar_por_numero(numero):
            return False, "Número de conta já existe."
        conta = Conta(numero=numero, cliente=cliente, saldo=saldo_inicial)
        self.contas.adicionar(conta)
        cliente.contas.append(conta)
        conta.registrar(f"Conta criada com saldo inicial R$ {saldo_inicial:.2f}")
        return True, "Conta criada."

    def listar_clientes(self) -> List[Cliente]:
        return self.clientes.todos()

class BancoApp:
    def __init__(self) -> None:
        self.cliente_repo = ClienteRepositoryMem()
        self.conta_repo = ContaRepositoryMem()
        self.clientes = ClienteService(self.cliente_repo, self.conta_repo)
        self.contas = ContaService(self.conta_repo)

    def criar_dados_mock(self) -> None:
        self.clientes.criar_cliente("Ana Silva", "11111111111")
        self.clientes.criar_cliente("Carlos Souza", "22222222222")
        self.clientes.criar_cliente("Mariana Costa", "33333333333")

        self.clientes.criar_conta("11111111111", 1001, 1000.0)
        self.clientes.criar_conta("22222222222", 1002, 500.0)
        self.clientes.criar_conta("33333333333", 1003, 2000.0)


def executar_cli() -> None:
    app = BancoApp()
    app.criar_dados_mock()

    while True:
        print("\n===== MENU BANCÁRIO (SOLID) =====")
        print("1. Listar clientes")
        print("2. Listar contas")
        print("3. Depositar")
        print("4. Sacar")
        print("5. Transferir")
        print("6. Criar cliente")
        print("7. Criar conta")
        print("8. Histórico de uma conta")
        print("9. Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            for c in app.clientes.listar_clientes():
                print(f"{c.nome} - CPF: {c.cpf} - Contas: {[ct.numero for ct in c.contas]}")
        elif opcao == "2":
            for ct in app.contas.listar_contas():
                print(f"Conta {ct.numero} - Titular: {ct.cliente.nome} - Saldo: R$ {ct.saldo:.2f}")
        elif opcao == "3":
            num = int(input("Número da conta: "))
            valor = float(input("Valor: "))
            ok, msg = app.contas.depositar(num, valor)
            print(("✅ " if ok else "❌ ") + msg)
        elif opcao == "4":
            num = int(input("Número da conta: "))
            valor = float(input("Valor: "))
            ok, msg = app.contas.sacar(num, valor)
            print(("✅ " if ok else "❌ ") + msg)
        elif opcao == "5":
            o = int(input("Conta de origem: "))
            d = int(input("Conta de destino: "))
            v = float(input("Valor: "))
            ok, msg = app.contas.transferir(o, d, v)
            print(("✅ " if ok else "❌ ") + msg)
        elif opcao == "6":
            nome = input("Nome: ")
            cpf = input("CPF (11 dígitos): ")
            ok, msg = app.clientes.criar_cliente(nome, cpf)
            print(("✅ " if ok else "❌ ") + msg)
        elif opcao == "7":
            cpf = input("CPF do titular: ")
            numero = int(input("Número da nova conta: "))
            saldo = float(input("Saldo inicial: "))
            ok, msg = app.clientes.criar_conta(cpf, numero, saldo)
            print(("✅ " if ok else "❌ ") + msg)
        elif opcao == "8":
            num = int(input("Número da conta: "))
            conta = app.conta_repo.buscar_por_numero(num)
            if not conta:
                print("❌ Conta não encontrada.")
            else:
                print(f"Histórico da conta {conta.numero}:")
                for h in conta.historico:
                    print(f"- {h.data_hora} | {h.descricao}")
        elif opcao == "9":
            print("🏦 Saindo...")
            break
        else:
            print("❌ Opção inválida.")


if __name__ == "__main__":
    executar_cli()