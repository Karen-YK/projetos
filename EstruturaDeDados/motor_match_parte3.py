
class OrderNode:
    def __init__(self, order_id, order_type, price, quantity, timestamp):
        self.order_id = order_id
        self.order_type = order_type.upper()
        self.price = float(price)
        self.quantity = int(quantity)
        self.timestamp = int(timestamp)
        self.next = None
        self.prev = None

    def __repr__(self):
        return (
            f"OrderNode(id={self.order_id}, type={self.order_type}, "
            f"price={self.price}, quantity={self.quantity}, ts={self.timestamp})"
        )


class TradeNode:
    def __init__(self, buy_id, sell_id, price, quantity, timestamp):
        self.buy_id = buy_id
        self.sell_id = sell_id
        self.price = float(price)
        self.quantity = int(quantity)
        self.timestamp = int(timestamp)
        self.next = None

    def __repr__(self):
        return (
            f"TradeNode(buy_id={self.buy_id}, sell_id={self.sell_id}, "
            f"price={self.price}, quantity={self.quantity}, ts={self.timestamp})"
        )


class DoublyLinkedList:
    def __init__(self, ascending=True):
        self.head = None
        self.tail = None
        self.ascending = ascending
        self.size = 0

    def is_empty(self):
        return self.head is None

    def peek_first(self):
        return self.head

    def insert_ordered(self, node):
        node.next = None
        node.prev = None

        if self.head is None:
            self.head = node
            self.tail = node
            self.size += 1
            return

        current = self.head
        while current is not None and self._should_go_after(node, current):
            current = current.next

        if current is None:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        elif current.prev is None:
            node.next = current
            current.prev = node
            self.head = node
        else:
            previous = current.prev
            previous.next = node
            node.prev = previous
            node.next = current
            current.prev = node

        self.size += 1

    def remove_node(self, node):
        if node is None:
            return

        if node.prev is None:
            self.head = node.next
        else:
            node.prev.next = node.next

        if node.next is None:
            self.tail = node.prev
        else:
            node.next.prev = node.prev

        node.next = None
        node.prev = None
        self.size -= 1

    def _should_go_after(self, new_node, current_node):
        if self.ascending:
            if new_node.price > current_node.price:
                return True
            if new_node.price < current_node.price:
                return False
        else:
            if new_node.price < current_node.price:
                return True
            if new_node.price > current_node.price:
                return False

        return new_node.timestamp >= current_node.timestamp

    def to_text(self):
        if self.head is None:
            return "[vazio]"

        result = ""
        current = self.head
        while current is not None:
            result += (
                f"(id={current.order_id}, tipo={current.order_type}, "
                f"preco={current.price:.2f}, qtd={current.quantity}, t={current.timestamp})"
            )
            if current.next is not None:
                result += " <-> "
            current = current.next
        return result


class OrderQueueNode:
    def __init__(self, order):
        self.order = order
        self.next = None


class OrderQueue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def is_empty(self):
        return self.front is None

    def enqueue(self, order):
        node = OrderQueueNode(order)
        if self.rear is None:
            self.front = node
            self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def dequeue(self):
        if self.front is None:
            return None

        node = self.front
        self.front = node.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return node.order


class StackNode:
    def __init__(self, value):
        self.value = value
        self.next = None


class IDStack:
    def __init__(self):
        self.top = None
        self.size = 0

    def is_empty(self):
        return self.top is None

    def push(self, value):
        node = StackNode(value)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self):
        if self.top is None:
            return None
        node = self.top
        self.top = node.next
        self.size -= 1
        return node.value

    def peek(self):
        if self.top is None:
            return None
        return self.top.value


class TradeLog:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, trade_node):
        trade_node.next = None

        if self.head is None:
            self.head = trade_node
            self.tail = trade_node
        else:
            self.tail.next = trade_node
            self.tail = trade_node

        self.size += 1

    def to_text(self):
        if self.head is None:
            return "[sem negociações]"

        result = ""
        current = self.head
        while current is not None:
            result += (
                f"(compra={current.buy_id}, venda={current.sell_id}, "
                f"preco_exec={current.price:.2f}, qtd={current.quantity}, t={current.timestamp})"
            )
            if current.next is not None:
                result += " -> "
            current = current.next
        return result


class MatchEngine:
    def __init__(self):
        self.entry_queue = OrderQueue()
        self.buy_book = DoublyLinkedList(ascending=False)
        self.sell_book = DoublyLinkedList(ascending=True)
        self.undo_stack = IDStack()
        self.trade_log = TradeLog()
        self.clock = 0

    def submit_order(self, order_id, order_type, price, quantity, timestamp=None):
        if timestamp is None:
            self.clock += 1
            timestamp = self.clock

        order = OrderNode(order_id, order_type, price, quantity, timestamp)
        self.entry_queue.enqueue(order)

    def process_all(self):
        while not self.entry_queue.is_empty():
            self.process_next()

    def process_next(self):
        order = self.entry_queue.dequeue()
        if order is None:
            return

        if order.order_type == "C":
            self.buy_book.insert_ordered(order)
        elif order.order_type == "V":
            self.sell_book.insert_ordered(order)
        else:
            raise ValueError("Tipo de ordem inválido. Use 'C' para compra ou 'V' para venda.")

        self.undo_stack.push(order.order_id)
        self.match()

    def match(self):
        while (
            self.buy_book.peek_first() is not None
            and self.sell_book.peek_first() is not None
            and self.buy_book.peek_first().price >= self.sell_book.peek_first().price
        ):
            buy_order = self.buy_book.peek_first()
            sell_order = self.sell_book.peek_first()

            executed_quantity = min(buy_order.quantity, sell_order.quantity)
            execution_price = sell_order.price

            trade = TradeNode(
                buy_id=buy_order.order_id,
                sell_id=sell_order.order_id,
                price=execution_price,
                quantity=executed_quantity,
                timestamp=max(buy_order.timestamp, sell_order.timestamp),
            )
            self.trade_log.append(trade)

            buy_order.quantity -= executed_quantity
            sell_order.quantity -= executed_quantity

            if buy_order.quantity == 0:
                self.buy_book.remove_node(buy_order)

            if sell_order.quantity == 0:
                self.sell_book.remove_node(sell_order)

    def status(self):
        return {
            "buy_book": self.buy_book.to_text(),
            "sell_book": self.sell_book.to_text(),
            "trades": self.trade_log.to_text(),
            "undo_top": self.undo_stack.peek(),
            "entry_queue_size": self.entry_queue.size,
            "buy_book_size": self.buy_book.size,
            "sell_book_size": self.sell_book.size,
            "trade_count": self.trade_log.size,
        }

    def print_status(self):
        info = self.status()
        print("Livro de Compras:", info["buy_book"])
        print("Livro de Vendas:", info["sell_book"])
        print("Negociações:", info["trades"])
        print("Topo da pilha de IDs:", info["undo_top"])
        print("Tamanho da fila de entrada:", info["entry_queue_size"])
        print("Total de negociações:", info["trade_count"])


if __name__ == "__main__":
    engine = MatchEngine()

    engine.submit_order(1, "C", 450.0, 1000, 1)
    engine.submit_order(2, "V", 400.0, 800, 2)
    engine.submit_order(3, "V", 460.0, 600, 3)
    engine.submit_order(4, "C", 455.0, 700, 4)
    engine.submit_order(5, "V", 450.0, 500, 5)

    engine.process_all()
    engine.print_status()
