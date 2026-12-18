# -*- coding: utf-8 -*-
"""
motor_match.py
================
Trabalho Pratico - Estrutura de Dados em Python (2026)
Parte 3: Motor de Match (Order Matching Engine)

ESCOPO DESTE FICHEIRO
----------------------
Este ficheiro entrega especificamente a Parte 3 do trabalho: o algoritmo
que casa (match) ordens de compra e venda, atualiza quantidades e remove
nos do Livro de Ofertas.

Para que o motor seja testavel de forma independente, os blocos abaixo
marcados como "SUPORTE (Partes 1/2)" contem implementacoes minimas das
estruturas (No, Fila, Pilha, Lista Ordenada) que, no projeto final, devem
ser as MESMAS classes construidas pelos colegas responsaveis por essas
partes. Antes de juntar ao repositorio do grupo, alinhem nomes de
atributos e metodos para nao duplicar logica.

RESTRICAO RESPEITADA
---------------------
Nao e usado list, collections.deque ou qualquer estrutura pronta do
Python para representar Fila, Pilha ou Livro de Ofertas. Tudo e construido
por encadeamento manual de nos (atributos .next / .prev).
A unica excecao e a lista `transacoes` devolvida por match_orders(), que
e apenas um LOG de saida (nao faz parte das estruturas centrais exigidas
pelo enunciado) - se o grupo preferir zero estruturas nativas em todo o
codigo, substituam-na por uma Fila propria.
"""

from typing import Optional, Dict, Any, Tuple


# =====================================================================
# SUPORTE (Partes 1/2) - No de Ordem
# =====================================================================
class OrdemNode:
    """
    Representa uma ordem de compra ou venda E, simultaneamente, o no
    da lista duplamente encadeada onde ela vive no Livro de Ofertas.

    Atributos exigidos pelo enunciado (secao 3.1):
        id (int), tipo ('C'/'V'), preco (float), quantidade (int),
        timestamp (t)

    Atributos extra necessarios para a lista duplamente encadeada:
        prev, next  -> ponteiros de religamento
        ativo       -> flag que indica se o no ainda esta "vivo" no
                        livro (False depois de cancelado ou totalmente
                        executado). Esta flag e o que permite o
                        cancelamento em O(1): em vez de procurar o nó
                        na lista, perguntamos diretamente a ele.
    """

    def __init__(self, id_ordem: int, tipo: str, preco: float,
                 quantidade: int, timestamp):
        if tipo not in ("C", "V"):
            raise ValueError("Tipo de ordem deve ser 'C' (compra) ou 'V' (venda).")
        if quantidade <= 0:
            raise ValueError("Quantidade deve ser positiva.")

        self.id = id_ordem
        self.tipo = tipo
        self.preco = float(preco)
        self.quantidade = int(quantidade)
        self.timestamp = timestamp

        self.prev: Optional["OrdemNode"] = None
        self.next: Optional["OrdemNode"] = None
        self.ativo: bool = True

    def __repr__(self):
        estado = "ativo" if self.ativo else "removido"
        return (f"Ordem(id={self.id}, {self.tipo}, preco={self.preco}, "
                f"qtd={self.quantidade}, {estado})")


# =====================================================================
# SUPORTE (Partes 1/2) - Fila de Entrada (FIFO, encadeada)
# =====================================================================
class _NoFila:
    __slots__ = ("ordem", "next")

    def __init__(self, ordem: OrdemNode):
        self.ordem = ordem
        self.next: Optional["_NoFila"] = None


class FilaEntrada:
    """Fila FIFO construida por encadeamento manual. enqueue/dequeue O(1)."""

    def __init__(self):
        self._head: Optional[_NoFila] = None
        self._tail: Optional[_NoFila] = None
        self.tamanho = 0

    def enqueue(self, ordem: OrdemNode) -> None:
        novo = _NoFila(ordem)
        if self._tail is None:
            self._head = self._tail = novo
        else:
            self._tail.next = novo
            self._tail = novo
        self.tamanho += 1

    def dequeue(self) -> Optional[OrdemNode]:
        if self._head is None:
            return None
        no = self._head
        self._head = no.next
        if self._head is None:
            self._tail = None
        self.tamanho -= 1
        return no.ordem

    def esta_vazia(self) -> bool:
        return self._head is None


# =====================================================================
# SUPORTE (Partes 1/2) - Pilha de Undo (LIFO, encadeada)
# =====================================================================
class _NoPilha:
    __slots__ = ("id_ordem", "ref_no", "next")

    def __init__(self, id_ordem: int, ref_no: OrdemNode):
        self.id_ordem = id_ordem
        self.ref_no = ref_no
        self.next: Optional["_NoPilha"] = None


class PilhaUndo:
    """
    Pilha LIFO construida por encadeamento manual.

    Guarda (id, referencia direta ao no) em vez de so o ID. O enunciado
    fala em "armazenar o ID", mas guardar tambem a referencia ao no e o
    que torna o cancelamento O(1) em vez de O(n): sem a referencia,
    seriamos obrigados a percorrer as listas do livro para encontrar o
    no com aquele ID.
    """

    def __init__(self):
        self._topo: Optional[_NoPilha] = None
        self.tamanho = 0

    def push(self, id_ordem: int, ref_no: OrdemNode) -> None:
        novo = _NoPilha(id_ordem, ref_no)
        novo.next = self._topo
        self._topo = novo
        self.tamanho += 1

    def pop(self) -> Optional[Tuple[int, OrdemNode]]:
        if self._topo is None:
            return None
        no = self._topo
        self._topo = no.next
        self.tamanho -= 1
        return (no.id_ordem, no.ref_no)

    def esta_vazia(self) -> bool:
        return self._topo is None


# =====================================================================
# SUPORTE (Partes 1/2) - Lista Duplamente Encadeada Ordenada (Livro)
# =====================================================================
class ListaOrdenada:
    """
    Lista duplamente encadeada que mantem as ordens sempre ordenadas por
    preco. Usada duas vezes no projeto: uma para Compras (decrescente) e
    uma para Vendas (crescente).

    Por que duplamente encadeada (e nao simples)?
        - Inserção ordenada precisa percorrer (O(n)) de qualquer forma,
          isso não muda.
        - A vantagem real do "duplo" aparece na REMOÇÃO: dado um no que
          já temos (vindo do match ou da pilha de undo), remover é O(1)
          porque religamos prev.next e next.prev diretamente, sem
          precisar percorrer a lista para descobrir quem é o vizinho
          anterior.
    """

    def __init__(self, decrescente: bool):
        # decrescente=True  -> Lista de Compras (melhor = maior preco)
        # decrescente=False -> Lista de Vendas  (melhor = menor preco)
        self.head: Optional[OrdemNode] = None
        self.tail: Optional[OrdemNode] = None
        self.decrescente = decrescente
        self.tamanho = 0

    def _existente_fica_antes(self, preco_existente: float, preco_novo: float) -> bool:
        """
        Decide se um no ja presente na lista deve continuar antes do
        novo. Em caso de preco igual, o existente fica antes (FIFO por
        ordem de chegada no mesmo nivel de preco) - e a regra padrao de
        prioridade preco-tempo usada em livros de ofertas reais.
        """
        if self.decrescente:
            return preco_existente >= preco_novo
        return preco_existente <= preco_novo

    def inserir_ordenado(self, ordem: OrdemNode) -> None:
        """Insere percorrendo os nos. Custo O(n) - documentado no relatorio."""
        ordem.prev = None
        ordem.next = None

        if self.head is None:
            self.head = self.tail = ordem
            self.tamanho += 1
            return

        cursor = self.head
        anterior = None
        while cursor is not None and self._existente_fica_antes(cursor.preco, ordem.preco):
            anterior = cursor
            cursor = cursor.next

        # Insere "ordem" entre anterior e cursor
        ordem.prev = anterior
        ordem.next = cursor

        if anterior is None:
            self.head = ordem
        else:
            anterior.next = ordem

        if cursor is None:
            self.tail = ordem
        else:
            cursor.prev = ordem

        self.tamanho += 1

    def remover_no(self, no: OrdemNode) -> bool:
        """Remove um no ja conhecido. Custo O(1) - religamento de ponteiros."""
        if no is None or not no.ativo:
            return False

        if no.prev is not None:
            no.prev.next = no.next
        else:
            self.head = no.next

        if no.next is not None:
            no.next.prev = no.prev
        else:
            self.tail = no.prev

        no.prev = None
        no.next = None
        no.ativo = False
        self.tamanho -= 1
        return True

    def esta_vazia(self) -> bool:
        return self.head is None


# =====================================================================
# PARTE 3 (minha entrega) - MOTOR DE MATCH
# =====================================================================

def adicionar_ordem(ordem: OrdemNode,
                     livro_compras: ListaOrdenada,
                     livro_vendas: ListaOrdenada,
                     pilha_undo: PilhaUndo) -> OrdemNode:
    """
    Insere a ordem no livro correto (Compras ou Vendas) de forma ordenada
    e regista o (id, no) na pilha de undo.

    Corresponde aos passos 3 (INSERCAO ORDENADA) e 4 (PUSH) do fluxograma
    do segundo PDF.

    Complexidade: O(n) - dominada pela insercao ordenada na lista.
    """
    if ordem.tipo == "C":
        livro_compras.inserir_ordenado(ordem)
    else:
        livro_vendas.inserir_ordenado(ordem)

    pilha_undo.push(ordem.id, ordem)
    return ordem


def cancelar_ultima_ordem(pilha_undo: PilhaUndo,
                           livro_compras: ListaOrdenada,
                           livro_vendas: ListaOrdenada) -> Dict[str, Any]:
    """
    Desfaz a ultima insercao registada na pilha de undo (cancelar/remover
    ordem). Usa a referencia direta ao no guardada na pilha, por isso nao
    percorre nenhuma lista para localizar a ordem.

    Trata explicitamente o caso de alerta do enunciado: a ordem no topo
    da pilha pode ja ter sido total ou parcialmente consumida pelo Motor
    de Match (ou ja ter sido removida antes). Nesse caso, no.ativo sera
    False e devolvemos uma falha informativa em vez de tentar remover
    algo que ja nao existe.

    Complexidade: O(1).
    """
    item = pilha_undo.pop()
    if item is None:
        return {"sucesso": False, "motivo": "pilha de undo vazia"}

    id_ordem, no_ordem = item

    if not no_ordem.ativo:
        return {
            "sucesso": False,
            "id": id_ordem,
            "motivo": "ordem ja foi total ou parcialmente executada/removida pelo motor de match",
        }

    livro = livro_compras if no_ordem.tipo == "C" else livro_vendas
    livro.remover_no(no_ordem)
    return {"sucesso": True, "id": id_ordem}


def match_orders(livro_compras: ListaOrdenada,
                  livro_vendas: ListaOrdenada) -> list:
    """
    Loop de correspondencia (passo 5 do fluxograma).

    Enquanto a melhor compra (head da lista de compras) pagar um preco
    >= ao pedido pela melhor venda (head da lista de vendas):
        1. negocia o minimo entre as duas quantidades;
        2. reduz a quantidade dos dois nos;
        3. remove (O(1)) qualquer no cuja quantidade tenha chegado a 0;
        4. repete, ja que o novo head pode tambem casar.

    O preco de execucao usado e o da ordem mais antiga entre as duas
    (quem chegou primeiro ao livro) - convencao "preco do maker". Esta
    e uma decisao de design nao explicitada no enunciado; confirmem com
    o grupo/professor se preferem outra regra (ex: sempre preco da venda).

    Complexidade: O(k), onde k = numero de transacoes geradas nesta
    chamada (cada iteracao remove pelo menos um no do livro, entao o
    loop nao pode rodar mais vezes do que ordens existentes).
    """
    transacoes = []

    while not livro_compras.esta_vazia() and not livro_vendas.esta_vazia():
        melhor_compra = livro_compras.head
        melhor_venda = livro_vendas.head

        if melhor_compra.preco < melhor_venda.preco:
            break  # condicao de match nao satisfeita: encerra o loop

        qtd_negociada = min(melhor_compra.quantidade, melhor_venda.quantidade)
        preco_execucao = (melhor_compra.preco
                           if melhor_compra.timestamp <= melhor_venda.timestamp
                           else melhor_venda.preco)

        melhor_compra.quantidade -= qtd_negociada
        melhor_venda.quantidade -= qtd_negociada

        transacoes.append({
            "id_compra": melhor_compra.id,
            "id_venda": melhor_venda.id,
            "preco": preco_execucao,
            "quantidade": qtd_negociada,
        })

        if melhor_compra.quantidade == 0:
            livro_compras.remover_no(melhor_compra)
        if melhor_venda.quantidade == 0:
            livro_vendas.remover_no(melhor_venda)

    return transacoes


def processar_nova_ordem(nova_ordem: OrdemNode,
                          fila_entrada: FilaEntrada,
                          livro_compras: ListaOrdenada,
                          livro_vendas: ListaOrdenada,
                          pilha_undo: PilhaUndo) -> list:
    """
    Orquestra o fluxo completo descrito no PDF 2 (passos 1 a 5):
    ENQUEUE -> DEQUEUE -> INSERCAO ORDENADA -> PUSH -> LOOP MATCH.

    Esta funcao e o "ponto de entrada" que o resto do grupo vai chamar
    sempre que uma nova ordem chegar ao sistema.
    """
    fila_entrada.enqueue(nova_ordem)
    ordem_a_processar = fila_entrada.dequeue()
    adicionar_ordem(ordem_a_processar, livro_compras, livro_vendas, pilha_undo)
    return match_orders(livro_compras, livro_vendas)


# =====================================================================
# DEMONSTRACAO - reproduz o exemplo numerico do PDF 2 (pagina 4)
# =====================================================================
if __name__ == "__main__":
    fila = FilaEntrada()
    livro_compras = ListaOrdenada(decrescente=True)
    livro_vendas = ListaOrdenada(decrescente=False)
    pilha_undo = PilhaUndo()

    # 1000 acoes por $450,00 (compra) chega primeiro
    ordem1 = OrdemNode(id_ordem=1, tipo="C", preco=450.0, quantidade=1000, timestamp=1)
    transacoes = processar_nova_ordem(ordem1, fila, livro_compras, livro_vendas, pilha_undo)
    print("Apos ordem 1 (compra 1000@450):", transacoes)

    # 800 acoes por $400,00 (venda) chega depois -> deve casar
    ordem2 = OrdemNode(id_ordem=2, tipo="V", preco=400.0, quantidade=800, timestamp=2)
    transacoes = processar_nova_ordem(ordem2, fila, livro_compras, livro_vendas, pilha_undo)
    print("Apos ordem 2 (venda 800@400):", transacoes)
    print("  Compras restantes:", livro_compras.head)
    print("  Vendas restantes :", livro_vendas.head)

    # 600 acoes por $460,00 (venda) - nao deve casar (460 > 450 restante)
    ordem3 = OrdemNode(id_ordem=3, tipo="V", preco=460.0, quantidade=600, timestamp=3)
    transacoes = processar_nova_ordem(ordem3, fila, livro_compras, livro_vendas, pilha_undo)
    print("Apos ordem 3 (venda 600@460):", transacoes, "(esperado: [])")
    print("  Compras restantes:", livro_compras.head)
    print("  Vendas restantes :", livro_vendas.head)

    # Teste de cancelamento da ultima ordem (ordem 3, ainda ativa)
    resultado_cancel = cancelar_ultima_ordem(pilha_undo, livro_compras, livro_vendas)
    print("Cancelamento da ultima ordem:", resultado_cancel)

    # Teste de cancelamento de uma ordem ja consumida (ordem 2, foi totalmente
    # executada no match acima, ja nao existe no livro)
    resultado_cancel_2 = cancelar_ultima_ordem(pilha_undo, livro_compras, livro_vendas)
    print("Tentativa de cancelar ordem ja executada:", resultado_cancel_2)
