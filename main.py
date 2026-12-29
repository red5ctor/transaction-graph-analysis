import pandas as pd
from collections import defaultdict
from typing import List, Dict, Tuple
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np


TRANSACTIONS_CSV = "transactions.csv"


# 1. Загрузка транзакций

def load_transactions(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


# 2. Построение графа

def build_transaction_graph(df: pd.DataFrame) -> Dict[str, List[str]]:
    g = defaultdict(list)
    for _, row in df.iterrows():
        u = str(row["sender"])
        v = str(row["receiver"])
        g[u].append(v)
    return g


def build_nx_digraph(graph: Dict[str, List[str]]) -> nx.DiGraph:
    G = nx.DiGraph()
    for u in graph:
        for v in graph[u]:
            G.add_edge(u, v)
    return G


def build_nx_undirected(graph: Dict[str, List[str]]) -> nx.Graph:
    G = nx.Graph()
    for u in graph:
        for v in graph[u]:
            G.add_edge(u, v)
    return G


# 3. Статистика графа

def graph_stats(graph: Dict[str, List[str]]):
    nodes = set(graph.keys())
    for v in graph.values():
        nodes.update(v)

    num_nodes = len(nodes)
    num_edges = sum(len(v) for v in graph.values())

    out_degrees = [len(graph[u]) for u in graph]
    avg_degree = np.mean(out_degrees) if out_degrees else 0
    max_degree = np.max(out_degrees) if out_degrees else 0

    print("\n=== Статистика графа ===")
    print("Количество вершин:", num_nodes)
    print("Количество рёбер:", num_edges)
    print("Средняя исходящая степень вершины:", avg_degree)
    print("Максимальная исходящая степень:", max_degree)

    if out_degrees:
        plt.figure()
        plt.hist(out_degrees, bins=20, color="skyblue", edgecolor="black")
        plt.title("Распределение исходящих степеней вершин")
        plt.xlabel("Исходящая степень")
        plt.ylabel("Количество вершин")
        plt.show()


# 4. Поиск циклов длины 3

def find_cycles_3(graph: Dict[str, List[str]]) -> List[Tuple[str, str, str]]:
    cycles = []
    for a in graph:
        for b in graph[a]:
            if b not in graph:
                continue
            for c in graph[b]:
                if c not in graph:
                    continue
                if a in graph[c]:
                    cycles.append((a, b, c))
    return cycles


# 5. Поиск циклов длины 4

def find_cycles_4(graph: Dict[str, List[str]]) -> List[Tuple[str, str, str, str]]:
    cycles = []
    for a in graph:
        for b in graph[a]:
            if b not in graph:
                continue
            for c in graph[b]:
                if c not in graph:
                    continue
                for d in graph[c]:
                    if d not in graph:
                        continue
                    if a in graph[d]:
                        cycles.append((a, b, c, d))
    return cycles


# 6. Топ узлов по количеству циклов

def top_nodes_in_cycles(cycles3: List[Tuple[str, str, str]]):
    counter = defaultdict(int)
    for a, b, c in cycles3:
        counter[a] += 1
        counter[b] += 1
        counter[c] += 1

    top10 = sorted(counter.items(), key=lambda x: x[1], reverse=True)[:10]

    print("\n=== Топ-10 узлов по количеству циклов длины 3 ===")
    for node, cnt in top10:
        print(f"{node}: {cnt}")

    return top10



# 7. Визуализация подграфа

def visualize_subgraph(graph: Dict[str, List[str]], center: str, depth: int = 1):
    G = nx.DiGraph()

    frontier = {center}
    visited = set()

    for _ in range(depth):
        new_frontier = set()
        for u in frontier:
            visited.add(u)
            for v in graph.get(u, []):
                G.add_edge(u, v)
                new_frontier.add(v)
        frontier = new_frontier

    if len(G.nodes) == 0:
        print(f"\nПодграф вокруг {center} пуст (нет исходящих рёбер).")
        return

    plt.figure(figsize=(8, 8))
    pos = nx.spring_layout(G, k=0.5, seed=42)
    nx.draw(
        G, pos,
        with_labels=True,
        node_size=800,
        node_color="lightblue",
        arrowsize=15,
        font_size=8
    )
    plt.title(f"Подграф вокруг узла {center} (глубина {depth})")
    plt.tight_layout()
    plt.show()

# 8. Мосты и точки сочленения

def articulation_points_and_bridges(graph: Dict[str, List[str]]):
    G = build_nx_undirected(graph)

    arts = list(nx.articulation_points(G))
    print("\n=== Точки сочленения ===")
    if arts:
        for v in arts[:20]:
            print(v)
        if len(arts) > 20:
            print(f"... всего {len(arts)} точек сочленения")
    else:
        print("Не найдено")

    br = list(nx.bridges(G))
    print("\n=== Мосты ===")
    if br:
        for e in br[:20]:
            print(e)
        if len(br) > 20:
            print(f"... всего {len(br)} мостов")
    else:
        print("Не найдено")

    return arts, br


# 9. Главная функция

def main():
    df = load_transactions(TRANSACTIONS_CSV)
    print("\nЗагружено транзакций:", len(df))

    graph = build_transaction_graph(df)

    graph_stats(graph)

    cycles3 = find_cycles_3(graph)
    print("\nЦиклов длины 3 найдено:", len(cycles3))
    pd.DataFrame(cycles3, columns=["A", "B", "C"]).to_csv("cycles3.csv", index=False)

    cycles4 = find_cycles_4(graph)
    print("Циклов длины 4 найдено:", len(cycles4))
    pd.DataFrame(cycles4, columns=["A", "B", "C", "D"]).to_csv("cycles4.csv", index=False)

    top_nodes_in_cycles(cycles3)

    articulation_points_and_bridges(graph)

    # Выбор центра для визуализации
    if cycles3:
        center = cycles3[0][0]
    else:
        center = next(iter(graph.keys()))

    visualize_subgraph(graph, center, depth=2)


if __name__ == "__main__":
    main()
