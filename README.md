# Revisão de Código – Aplicação de Princípios SOLID

Este repositório contém uma atividade de revisão de código aplicando os princípios **SOLID** (SRP, OCP, LSP, ISP, DIP) a um sistema bancário simples em Python.

## Estrutura
```
original/
  └── OriginalClasses.py
solid/
  └── RefactoredClasses.py
README.md
```

---

## Classe: `Conta`

### Classe Original
```python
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
```

### Princípio SOLID Aplicado
**SRP – Responsabilidade Única** e **DIP – Inversão de Dependência**.  
Problema: a entidade `Conta` executava regras de negócio **e** responsabilidades de saída (prints), além de realizar transferência acoplando-se a outra conta diretamente.  
Aplicação: movemos a orquestração de operações para `ContaService` (camada de aplicação), e a entidade `Conta` ficou responsável apenas por **estado** e **registro de histórico**.

### Classe Refatorada
```python
@dataclass
class Conta:
    numero: int
    cliente: Cliente
    saldo: float = 0.0
    historico: List[HistoricoItem] = field(default_factory=list)

    def registrar(self, descricao: str) -> None:
        self.historico.append(HistoricoItem(datetime.now(), descricao))
```

---

## Classe: `Banco` → Serviços + Repositórios

### Classe Original
```python
class Banco:
    def __init__(self):
        self.clientes = []
        self.contas = []

    def criar_dados_mock(self):
        # ... popula dados
        pass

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
```

### Princípio SOLID Aplicado
**ISP – Segregação de Interfaces** e **DIP – Inversão de Dependência**.  
Problemas: `Banco` concentrava responsabilidades de armazenamento, listagem e busca, além de acoplamento a listas internas.  
Aplicação: criamos **interfaces** (`IContaRepository`, `IClienteRepository`) e implementações em memória, além dos **serviços** `ContaService` e `ClienteService`. O código cliente depende de **abstrações**, não de implementações concretas, facilitando a troca para banco de dados futuramente.

### Classes Refatoradas (trechos)
```python
class IContaRepository(Protocol):
    def adicionar(self, conta: Conta) -> None: ...
    def buscar_por_numero(self, numero: int) -> Optional[Conta]: ...
    def todas(self) -> List[Conta]: ...

class ContaRepositoryMem(IContaRepository):
    def __init__(self):
        self._contas: Dict[int, Conta] = {}

class ContaService:
    def __init__(self, contas: IContaRepository):
        self.contas = contas
```

---

## Módulo de Menu (UI) → `executar_cli`

### Classe/Método Original
```python
def menu():
    pass
```

### Princípio SOLID Aplicado
**SRP** e **OCP**.  
Problema: a função misturava UI com regra de negócio nas entidades.  
Aplicação: criamos `BancoApp` como fachada para **serviços** e a função `executar_cli()` apenas **interage com o usuário**. Adicionar novas operações fica mais simples (OCP), sem editar entidades.

### Trecho Refatorado
```python
class BancoApp:
    def __init__(self):
        self.client_repo = ClienteRepositoryMem()
        self.conta_repo = ContaRepositoryMem()
        self.clientes = ClienteService(self.client_repo, self.conta_repo)
        self.contas = ContaService(self.conta_repo)

def executar_cli():
    app = BancoApp()
    app.criar_dados_mock()
```

---

## Como executar

### Versão original
```bash
python original/OriginalClasses.py
```

### Versão SOLID
```bash
python solid/RefactoredClasses.py
```

---

## Observações Didáticas
- **SRP**: entidades só com estado e regras inerentes; serviços orquestram cenários.
- **OCP**: novos meios de persistência (ex.: troca de *repository* em memória por banco) sem alterar serviços.
- **LSP**: preparado para especializar contas no futuro (ex.: `ContaCorrente`, `ContaPoupanca`) mantendo a mesma interface de `Conta`.
- **ISP**: interfaces pequenas e focadas (`IContaRepository`, `IClienteRepository`).
- **DIP**: serviços dependem de **abstrações** (protocols), não de implementações concretas.

---

## Licença
Uso educacional.