from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Iterable

SOURCE = "Джерело"
SINK = "Стік"
TERMINALS = ("Термінал 1", "Термінал 2")
WAREHOUSES = ("Склад 1", "Склад 2", "Склад 3", "Склад 4")
STORES = tuple(f"Магазин {number}" for number in range(1, 15))

# Дані з умови задачі: ребро "звідки", ребро "куди", пропускна здатність.
LOGISTICS_EDGES = (
    ("Термінал 1", "Склад 1", 25),
    ("Термінал 1", "Склад 2", 20),
    ("Термінал 1", "Склад 3", 15),
    ("Термінал 2", "Склад 3", 15),
    ("Термінал 2", "Склад 4", 30),
    ("Термінал 2", "Склад 2", 10),
    ("Склад 1", "Магазин 1", 15),
    ("Склад 1", "Магазин 2", 10),
    ("Склад 1", "Магазин 3", 20),
    ("Склад 2", "Магазин 4", 15),
    ("Склад 2", "Магазин 5", 10),
    ("Склад 2", "Магазин 6", 25),
    ("Склад 3", "Магазин 7", 20),
    ("Склад 3", "Магазин 8", 15),
    ("Склад 3", "Магазин 9", 10),
    ("Склад 4", "Магазин 10", 20),
    ("Склад 4", "Магазин 11", 10),
    ("Склад 4", "Магазин 12", 15),
    ("Склад 4", "Магазин 13", 5),
    ("Склад 4", "Магазин 14", 10),
)


@dataclass
class FlowEdge:
    to_node: str
    reverse_index: int
    capacity: int
    original_capacity: int

    @property
    def flow(self) -> int:
        return self.original_capacity - self.capacity


class FlowNetwork:
    def __init__(self) -> None:
        self.graph: dict[str, list[FlowEdge]] = defaultdict(list)
        self.edge_by_pair: dict[tuple[str, str], FlowEdge] = {}

    def add_edge(self, from_node: str, to_node: str, capacity: int) -> None:
        if capacity < 0:
            raise ValueError("Пропускна здатність не може бути від'ємною.")

        forward = FlowEdge(to_node, len(self.graph[to_node]), capacity, capacity)
        backward = FlowEdge(from_node, len(self.graph[from_node]), 0, 0)
        self.graph[from_node].append(forward)
        self.graph[to_node].append(backward)
        self.edge_by_pair[(from_node, to_node)] = forward

    def edmonds_karp(self, source: str, sink: str) -> int:
        max_flow = 0

        while True:
            parent = self._find_augmenting_path(source, sink)
            if sink not in parent:
                return max_flow

            bottleneck = self._path_bottleneck(parent, source, sink)
            self._push_flow(parent, source, sink, bottleneck)
            max_flow += bottleneck

    def _find_augmenting_path(
        self, source: str, sink: str
    ) -> dict[str, tuple[str, FlowEdge] | None]:
        parent: dict[str, tuple[str, FlowEdge] | None] = {source: None}
        queue: deque[str] = deque([source])

        while queue:
            current = queue.popleft()
            for edge in self.graph[current]:
                if edge.capacity > 0 and edge.to_node not in parent:
                    parent[edge.to_node] = (current, edge)
                    if edge.to_node == sink:
                        return parent
                    queue.append(edge.to_node)

        return parent

    def _path_bottleneck(
        self, parent: dict[str, tuple[str, FlowEdge] | None], source: str, sink: str
    ) -> int:
        bottleneck = float("inf")
        current = sink

        while current != source:
            previous, edge = parent[current]  # type: ignore[misc]
            bottleneck = min(bottleneck, edge.capacity)
            current = previous

        return int(bottleneck)

    def _push_flow(
        self,
        parent: dict[str, tuple[str, FlowEdge] | None],
        source: str,
        sink: str,
        amount: int,
    ) -> None:
        current = sink

        while current != source:
            previous, edge = parent[current]  # type: ignore[misc]
            edge.capacity -= amount
            reverse = self.graph[edge.to_node][edge.reverse_index]
            reverse.capacity += amount
            current = previous

    def flow_between(self, from_node: str, to_node: str) -> int:
        return self.edge_by_pair[(from_node, to_node)].flow


def build_logistics_network() -> FlowNetwork:
    network = FlowNetwork()

    outgoing_from_terminals = _capacity_totals(LOGISTICS_EDGES, index=0)
    incoming_to_stores = _capacity_totals(LOGISTICS_EDGES, index=1)

    for terminal in TERMINALS:
        network.add_edge(SOURCE, terminal, outgoing_from_terminals[terminal])

    for from_node, to_node, capacity in LOGISTICS_EDGES:
        network.add_edge(from_node, to_node, capacity)

    for store in STORES:
        network.add_edge(store, SINK, incoming_to_stores[store])

    return network


def _capacity_totals(
    edges: Iterable[tuple[str, str, int]], index: int
) -> defaultdict[str, int]:
    totals: defaultdict[str, int] = defaultdict(int)
    for edge in edges:
        totals[edge[index]] += edge[2]
    return totals


def terminal_store_flows(network: FlowNetwork) -> dict[tuple[str, str], int]:
    flows = {(terminal, store): 0 for terminal in TERMINALS for store in STORES}

    warehouse_store_remainder: dict[str, list[list[int | str]]] = {
        warehouse: [] for warehouse in WAREHOUSES
    }
    for warehouse, store, _capacity in LOGISTICS_EDGES:
        if warehouse in WAREHOUSES and store in STORES:
            warehouse_store_remainder[warehouse].append(
                [store, network.flow_between(warehouse, store)]
            )

    # Розкладаємо потік через склади на зрозумілі маршрути "термінал -> магазин".
    for terminal in TERMINALS:
        for from_node, warehouse, _capacity in LOGISTICS_EDGES:
            if from_node != terminal:
                continue

            remaining = network.flow_between(terminal, warehouse)
            for store_flow in warehouse_store_remainder[warehouse]:
                if remaining == 0:
                    break
                store = str(store_flow[0])
                available = int(store_flow[1])
                sent = min(remaining, available)
                flows[(terminal, store)] += sent
                store_flow[1] = available - sent
                remaining -= sent

    return flows


def terminal_totals(flows: dict[tuple[str, str], int]) -> dict[str, int]:
    return {
        terminal: sum(flows[(terminal, store)] for store in STORES)
        for terminal in TERMINALS
    }


def store_totals(flows: dict[tuple[str, str], int]) -> dict[str, int]:
    return {
        store: sum(flows[(terminal, store)] for terminal in TERMINALS)
        for store in STORES
    }


def format_table(headers: tuple[str, ...], rows: list[tuple[object, ...]]) -> str:
    string_rows = [tuple(str(value) for value in row) for row in rows]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in string_rows))
        for index in range(len(headers))
    ]
    separator = "-+-".join("-" * width for width in widths)
    header = " | ".join(
        headers[index].ljust(widths[index]) for index in range(len(headers))
    )
    body = [
        " | ".join(row[index].ljust(widths[index]) for index in range(len(headers)))
        for row in string_rows
    ]
    return "\n".join([header, separator, *body])


def print_report() -> None:
    network = build_logistics_network()
    max_flow = network.edmonds_karp(SOURCE, SINK)
    flows = terminal_store_flows(network)
    terminal_summary = terminal_totals(flows)
    store_summary = store_totals(flows)

    rows = [
        (terminal, store, flows[(terminal, store)])
        for terminal in TERMINALS
        for store in STORES
    ]

    print("Завдання 1. Максимальний потік у логістичній мережі")
    print(f"Максимальний потік: {max_flow} одиниць\n")
    print(
        "Примітка: за відсутності фіксованого попиту магазинів існує кілька "
        "оптимальних розподілів. Нижче наведено один коректний розподіл, "
        "отриманий реалізованим алгоритмом."
    )
    print("Таблиця фактичних потоків між терміналами та магазинами:")
    print(format_table(("Термінал", "Магазин", "Фактичний потік"), rows))

    print("\nВідповіді на запитання:")
    best_terminal = max(terminal_summary, key=terminal_summary.get)
    print(
        "1. Найбільший потік забезпечує "
        f"{best_terminal}: {terminal_summary[best_terminal]} одиниць. "
        f"{TERMINALS[1]} забезпечує {terminal_summary[TERMINALS[1]]} одиниць."
    )

    small_edges = sorted(LOGISTICS_EDGES, key=lambda edge: edge[2])[:5]
    small_edges_text = ", ".join(
        f"{from_node} -> {to_node} ({capacity})"
        for from_node, to_node, capacity in small_edges
    )
    print(
        "2. Найменшу пропускну здатність мають маршрути: "
        f"{small_edges_text}. Вони обмежують локальні поставки, але загальний "
        "максимальний потік зараз визначається сумарними ребрами від терміналів "
        "до складів."
    )

    min_received = min(store_summary.values())
    stores_with_min_flow = [
        store for store, total in store_summary.items() if total == min_received
    ]
    print(
        "3. Найменше товарів отримали "
        f"{', '.join(stores_with_min_flow)}: {min_received} одиниць. "
        "Це наслідок одного з можливих оптимальних розподілів потоку. "
        "Збільшення їхніх складських ребер саме по собі не збільшить загальний "
        "потік, доки не збільшити пропускну здатність між терміналами і складами."
    )

    print(
        "4. Головне вузьке місце мережі - ребра від терміналів до складів: "
        "їхня сумарна пропускна здатність дорівнює 115 одиницям, і алгоритм "
        "наситив її повністю. Ребра від складів до магазинів мають сумарно "
        "200 одиниць, тобто мають значний резерв."
    )


if __name__ == "__main__":
    print_report()
