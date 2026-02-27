"""
Electrical Percolation Simulation Using Stars
=========================================

This module simulates electrical percolation in a 2D space using randomly placed 3-point stars.
It calculates cluster formation, percolation properties, and electrical resistance
considering thermal effects and quantum tunneling.

Author: Wlado
Date: 2025-02-22
Version: 1.0

Dependencies:
    - numpy
    - matplotlib
    - openpyxl
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from collections import defaultdict
from matplotlib import colormaps
from openpyxl import Workbook
from typing import List, Tuple, Dict, Any, Optional

def is_percolating_cluster(cluster: List[Tuple[float, float, float, float, float, float, float, float]], 
                           width: float, height: float) -> bool:
    """
    Check if a cluster of stars percolates from left to right boundary.
    
    Args:
        cluster: List of stars represented as (x1, y1, x2, y2, x3, y3, x4, y4)
        width: Width of the simulation space
        height: Height of the simulation space
        
    Returns:
        bool: True if cluster percolates, False otherwise
    """
    touches_left = False
    touches_right = False
    for star in cluster:
        x1, y1, x2, y2, x3, y3, x4, y4 = star
        # Check if star touches left or right boundary
        if x1 <= 0 or x2 <= 0 or x3 <= 0 or x4 <= 0:
            touches_left = True
        if x1 >= width or x2 >= width or x3 >= width or x4 >= width:
            touches_right = True

        # If cluster touches both boundaries
        if touches_left and touches_right:
            return True
    return False

def stars_intersect(star1: Tuple[float, float, float, float, float, float, float, float], 
                    star2: Tuple[float, float, float, float, float, float, float, float]) -> bool:
    """
    Check if two stars intersect using computational geometry.
    
    Args:
        star1: First star as (x1, y1, x2, y2, x3, y3, x4, y4)
        star2: Second star as (x5, y5, x6, y6, x7, y7, x8, y8)
        
    Returns:
        bool: True if stars intersect, False otherwise
    """
    x1, y1, x2, y2, x3, y3, x4, y4 = star1
    x5, y5, x6, y6, x7, y7, x8, y8 = star2

    def ccw(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float]) -> bool:
        return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])

    def segment_intersect(A: Tuple[float, float], B: Tuple[float, float], 
                         C: Tuple[float, float], D: Tuple[float, float]) -> bool:
        return ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D)

    # Check if any star arms intersect
    star1_arms = [(x1, y1, x2, y2), (x1, y1, x3, y3), (x1, y1, x4, y4)]
    star2_arms = [(x5, y5, x6, y6), (x5, y5, x7, y7), (x5, y5, x8, y8)]
    
    for arm1 in star1_arms:
        for arm2 in star2_arms:
            if segment_intersect((arm1[0], arm1[1]), (arm1[2], arm1[3]), 
                               (arm2[0], arm2[1]), (arm2[2], arm2[3])):
                return True

    return False

def split_into_subgraphs(graph: Dict[Any, List[Any]]) -> List[Dict[Any, List[Any]]]:
    from collections import defaultdict, deque

    # Identify high-degree nodes
    # Визначення вузлів із високим ступенем
    critical_nodes = {node for node, neighbors in graph.items() if len(neighbors) > 2}

    # Ітеративна реалізація обходу в ширину (BFS)
    def iterative_dfs(start_node):
        stack = [start_node]
        subgraph = defaultdict(list)
        visited.add(start_node)

        while stack:
            current = stack.pop()
            for neighbor in graph[current]:
                neighbor_node = neighbor[1]
                if neighbor_node not in visited and neighbor_node not in critical_nodes:
                    visited.add(neighbor_node)
                    stack.append(neighbor_node)
                    subgraph[current].append(neighbor)
                    subgraph[neighbor_node].append((neighbor[0], current))  # Додати зв’язок у зворотному напрямку

        return subgraph

    subgraphs = []
    visited = set()

    # Ітерація по копії ключів графа
    for node in list(graph.keys()):  # Використання `list(graph.keys())` для копії ключів
        if node not in visited and node not in critical_nodes:
            subgraph = iterative_dfs(node)
            subgraphs.append(subgraph)

    return subgraphs

def generate_stars(width: float, height: float, probability: float, 
                   star_length: float = 1.0) -> List[Tuple[float, float, float, float, float, float, float, float]]:
    """
    Generate 3-point stars with specified probability.

    Args:
        width: Width of the field
        height: Height of the field
        probability: Probability of star generation
        star_length: Length of each star arm (default 1.0 nm)

    Returns:
        List of stars as (x1, y1, x2, y2, x3, y3, x4, y4) tuples
    """
    stars = []
    num_stars = int(width * height * probability)
    
    for _ in range(num_stars):
        # Starting point of star
        x1, y1 = np.random.uniform(0, width), np.random.uniform(0, height)
        
        # Random angle for star orientation
        angle = np.random.uniform(0, 2 * np.pi)
        
        # Calculate endpoints of star arms (120° apart)
        x2, y2 = x1 + star_length * np.cos(angle), y1 + star_length * np.sin(angle)
        x3, y3 = x1 + star_length * np.cos(angle + 2 * np.pi / 3), y1 + star_length * np.sin(angle + 2 * np.pi / 3)
        x4, y4 = x1 + star_length * np.cos(angle + 4 * np.pi / 3), y1 + star_length * np.sin(angle + 4 * np.pi / 3)
        
        stars.append((x1, y1, x2, y2, x3, y3, x4, y4))
    return stars

def cluster_stars(stars: List[Tuple[float, float, float, float, float, float, float, float]]) -> List[List[Tuple[float, float, float, float, float, float, float, float]]]:
    """
    Group stars into clusters based on intersection.
    
    Args:
        stars: List of stars to cluster
        
    Returns:
        List of clusters, where each cluster is a list of intersecting stars
    """
    adjacency_list = defaultdict(list)
    for i, star1 in enumerate(stars):
        for j, star2 in enumerate(stars):
            if i != j and stars_intersect(star1, star2):
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    visited = set()
    clusters = []

    def dfs(node: int, cluster: List[Tuple[float, float, float, float, float, float, float, float]]) -> None:
        visited.add(node)
        cluster.append(stars[node])
        for neighbor in adjacency_list[node]:
            if neighbor not in visited:
                dfs(neighbor, cluster)

    for i in range(len(stars)):
        if i not in visited:
            cluster = []
            dfs(i, cluster)
            clusters.append(cluster)

    return clusters

def determine_connection_type(cluster: List[Tuple[float, float, float, float, float, float, float, float]]) -> str:
    """
    Determine the connection type of a cluster (series, parallel, or combined).
    
    Args:
        cluster: List of stars represented as (x1, y1, x2, y2, x3, y3, x4, y4)
        
    Returns:
        str: Connection type - 'послідовне' (series), 'паралельне' (parallel), or 'комбіноване' (combined)
    """
    adjacency_list = defaultdict(list)
    for i, star1 in enumerate(cluster):
        for j, star2 in enumerate(cluster):
            if i != j and stars_intersect(star1, star2):
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    degrees = [len(neighbors) for neighbors in adjacency_list.values()]
    
    if all(d == 2 for d in degrees):  # All vertices have two connections
        return "послідовне"
    elif any(d > 2 for d in degrees):  # Vertices with more than two connections
        return "паралельне"
    else:
        return "комбіноване"

def calculate_cluster_resistance(cluster: List[Tuple[float, float, float, float, float, float, float, float]], 
                                 current: float = 1e-5, time: float = 1, mass: float = 1e-12, 
                                 heat_capacity: float = 700, alpha: float = 0.001, gamma: float = 1, 
                                 barrier_energy: float = 1) -> float:
    """
    Обчислює загальний опір кластера з урахуванням нагрівання та квантового тунелювання.
    
    Args:
        cluster: List of stars represented as (x1, y1, x2, y2, x3, y3, x4, y4)
        current: Струм через кутики (А)
        time: Час проходження струму (с)
        mass: Маса кутика (кг)
        heat_capacity: Теплоємність матеріалу (Дж/(кг·К))
        alpha: Температурний коефіцієнт опору (К^-1)
        gamma: Коефіцієнт, що залежить від маси електрона та енергії бар'єра
        barrier_energy: Енергія бар'єра
        
    Returns:
        float: Загальний опір кластера (Ом)

    Параметри:
        cluster (list): Список кутиків у кластері.
        current (float): Струм через кутики (А).
        time (float): Час проходження струму (с).
        mass (float): Маса кутика (кг).
        heat_capacity (float): Теплоємність матеріалу (Дж/(кг·К)).
        alpha (float): Температурний коефіцієнт опору (К^-1).
        gamma (float): Коефіцієнт, що залежить від маси електрона та енергії бар'єра.
        barrier_energy (float): Енергія бар'єра.

    Повертає:
        float: Загальний опір кластера (Ом).
    """
    resistance_per_nm = 1e-14  # Ом на нанометр

    # Розрахунок довжин сторін кутиків і часток, що задіяні
    stick_resistances = []
    tunneling_probabilities = []
    for angle in cluster:
        x1, y1, x2, y2, x3, y3, x4, y4 = angle
        length1 = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)  # Довжина першої сторони
        length2 = np.sqrt((x3 - x2) ** 2 + (y3 - y2) ** 2)  # Довжина другої сторони
        length3 = np.sqrt((x4 - x3) ** 2 + (y4 - y3) ** 2)  # Довжина третьої сторони

        # Початковий опір кожної сторони
        R0_1 = length1 * resistance_per_nm
        R0_2 = length2 * resistance_per_nm
        R0_3 = length3 * resistance_per_nm

        # Обчислення тепла за законом Джоуля-Ленца
        Q1 = current**2 * R0_1 * time
        Q2 = current**2 * R0_2 * time
        Q3 = current**2 * R0_3 * time

        # Зміна температури
        delta_T1 = Q1 / (mass * heat_capacity)
        delta_T2 = Q2 / (mass * heat_capacity)
        delta_T3 = Q3 / (mass * heat_capacity)

        # Оновлений опір з урахуванням нагрівання
        R_updated1 = R0_1 * (1 + alpha * delta_T1)
        R_updated2 = R0_2 * (1 + alpha * delta_T2)
        R_updated3 = R0_3 * (1 + alpha * delta_T3)

        # Ймовірність тунелювання
        tunneling_probability1 = np.exp(-2 * gamma * length1)
        tunneling_probability2 = np.exp(-2 * gamma * length2)
        tunneling_probability3 = np.exp(-2 * gamma * length3)
        tunneling_probabilities.append(tunneling_probability1)
        tunneling_probabilities.append(tunneling_probability2)
        tunneling_probabilities.append(tunneling_probability3)

        stick_resistances.append(R_updated1)
        stick_resistances.append(R_updated2)
        stick_resistances.append(R_updated3)

    # Визначення типу підключення (послідовне, паралельне, комбіноване)
    connection_type = determine_connection_type(cluster)

    # Обчислення загального опору в залежності від типу підключення
    if connection_type == "послідовне":
        total_resistance = sum(stick_resistances)
    elif connection_type == "паралельне":
        total_resistance = 1 / sum(1 / r for r in stick_resistances if r != 0)
    elif connection_type == "комбіноване":
        # Для комбінованого підключення обчислюємо опір як суму опорів підграфів
        total_resistance = sum(stick_resistances)  # Спрощений випадок, може вимагати уточнення

    # Врахування квантового тунелювання
    total_tunneling_effect = np.prod(tunneling_probabilities)
    total_resistance *= (1 - total_tunneling_effect)

    return total_resistance

def calculate_volume_percentage(stars: List[Tuple[float, float, float, float, float, float, float, float]], 
                              width: float, height: float) -> float:
    """
    Calculate the volume percentage of stars in the space.

    Args:
        stars: List of stars in the space
        width: Width of the space
        height: Height of the space

    Returns:
        float: Volume percentage of stars in the space
    """
    total_area = width * height
    occupied_area = 0

    for star in stars:
        x1, y1, x2, y2, x3, y3, x4, y4 = star
        # Calculate triangle areas using coordinate formula
        area1 = abs((x1*(y2 - y3) + x2*(y3 - y1) + x3*(y1 - y2)) / 2)
        area2 = abs((x1*(y3 - y4) + x3*(y4 - y1) + x4*(y1 - y3)) / 2)
        area3 = abs((x1*(y2 - y4) + x2*(y4 - y1) + x4*(y1 - y2)) / 2)
        occupied_area += area1 + area2 + area3

    volume_percentage = (occupied_area / total_area) * 100
    return volume_percentage

def build_cluster_graph(cluster: List[Tuple[float, float, float, float, float, float, float, float]]) -> Dict[Tuple[float, float], List[Tuple[float, float]]]:
    """
    Build a graph representation of a cluster.
    
    Args:
        cluster: List of stars in the cluster
        
    Returns:
        Graph representation as adjacency list
    """
    graph = defaultdict(list)
    for star in cluster:
        x1, y1, x2, y2, x3, y3, x4, y4 = star
        graph[(x1, y1)].append((x2, y2))
        graph[(x2, y2)].append((x1, y1))
        graph[(x1, y1)].append((x3, y3))
        graph[(x3, y3)].append((x1, y1))
        graph[(x1, y1)].append((x4, y4))
        graph[(x4, y4)].append((x1, y1))
    return graph

def calculate_total_conductivity(clusters: List[List[Tuple[float, float, float, float, float, float, float, float]]], 
                              alpha: float = 0.1, beta: float = 0.1, 
                              current: float = 1e-5, time: float = 1, 
                              mass: float = 1e-12, heat_capacity: float = 700, 
                              gamma: float = 1, barrier_energy: float = 1) -> float:
    """
    Calculate total conductivity of all clusters.
    
    Args:
        clusters: List of clusters
        alpha: Temperature coefficient
        beta: Additional coefficient
        current: Current (A)
        time: Time (s)
        mass: Mass (kg)
        heat_capacity: Heat capacity
        gamma: Gamma coefficient
        barrier_energy: Barrier energy
        
    Returns:
        Total conductivity
    """
    total_conductivity = 0

    for cluster in clusters:
        if cluster:  # Check if cluster is not empty
            cluster_resistance = calculate_cluster_resistance(cluster, current, time, 
                                                            mass, heat_capacity, alpha, 
                                                            gamma, barrier_energy)
            if cluster_resistance > 0:
                cluster_conductivity = 1 / cluster_resistance
                total_conductivity += cluster_conductivity

    return total_conductivity

def run_simulation_and_collect_data(width: float, height: float, num_experiments: int) -> List[Tuple[List[float], List[float]]]:
    """
    Run multiple simulations and collect data.
    
    Args:
        width: Width of simulation space
        height: Height of simulation space
        num_experiments: Number of experiments to run
        
    Returns:
        List of results, each containing (volume_percentages, conductivities)
    """
    results = []

    for simulation_id in range(1, num_experiments + 1):
        volume_percentages = []
        conductivities = []

        for probability in np.arange(0, 200.5, 0.5):
            probability /= 100  # Convert to fractional value
            stars = generate_stars(width, height, probability)
            clusters = cluster_stars(stars)

            # Calculate volume percentage
            volume_percentage = calculate_volume_percentage(stars, width, height)
            volume_percentages.append(volume_percentage)

            # Calculate conductivity
            total_conductivity = calculate_total_conductivity(clusters)
            conductivities.append(total_conductivity)

        results.append((volume_percentages, conductivities))

    return results

def plot_all_simulations(results: List[Tuple[List[float], List[float]]], num_experiments: int, excel_filename: str = "star_simulation_results.xlsx") -> None:
    """
    Plot all simulation results on a single graph and save to Excel.
    
    Args:
        results: List of simulation results
        num_experiments: Number of experiments
        excel_filename: Name of Excel file to save data
    """
    # Create new Excel file
    wb = Workbook()
    ws = wb.active
    ws.title = "Simulation Data"
    
    # Write headers
    ws.append(["Simulation ID", "Volume Percentage (%)", "Conductivity (S)"])
    
    # Visualize graphs
    plt.figure(figsize=(12, 8))
    
    for simulation_id, (volume_percentages, conductivities) in enumerate(results, start=1):
        # Write data to Excel
        for volume, conductivity in zip(volume_percentages, conductivities):
            ws.append([simulation_id, volume, conductivity])
        
        # Plot graph
        plt.plot(volume_percentages, conductivities, label=f'Simulation {simulation_id}', alpha=0.6)
    
    # Configure graph
    plt.xlabel('Volume Percentage (%)')
    plt.ylabel('Conductivity (S)')
    plt.title(f'Conductivity vs Volume Percentage for {num_experiments} Simulations (Stars)')
    plt.legend(fontsize='small', ncol=2, loc='upper left', bbox_to_anchor=(1, 1))
    plt.grid(True)
    plt.tight_layout()
    
    # Save graph
    plt.savefig("star_simulation_plot.png", dpi=300, bbox_inches='tight')
    plt.show()
    
    # Save Excel file
    wb.save(excel_filename)
    print(f"Data saved to file: {excel_filename}")

def visualize_experiment(width: float = 10, height: float = 10, probability: float = 0.3) -> None:
    """
    Visualize an experiment with 3-point stars.

    Args:
        width: Width of the field
        height: Height of the field
        probability: Probability of star generation
    """
    stars = generate_stars(width, height, probability)
    clusters = cluster_stars(stars)
    percolating_clusters = [cluster for cluster in clusters if is_percolating_cluster(cluster, width, height)]
    
    plt.figure(figsize=(8, 8))
    ax = plt.gca()
    
    # Display all stars with colors
    colors = plt.cm.rainbow(np.linspace(0, 1, len(clusters)))
    for i, cluster in enumerate(clusters):
        for star in cluster:
            x1, y1, x2, y2, x3, y3, x4, y4 = star
            ax.plot([x1, x2], [y1, y2], color=colors[i], alpha=0.5)  # First arm
            ax.plot([x1, x3], [y1, y3], color=colors[i], alpha=0.5)  # Second arm
            ax.plot([x1, x4], [y1, y4], color=colors[i], alpha=0.5)  # Third arm
    
    # Display percolating clusters with thicker lines
    for cluster in percolating_clusters:
        for star in cluster:
            x1, y1, x2, y2, x3, y3, x4, y4 = star
            ax.plot([x1, x2], [y1, y2], color='black', linewidth=2)  # First arm
            ax.plot([x1, x3], [y1, y3], color='black', linewidth=2)  # Second arm
            ax.plot([x1, x4], [y1, y4], color='black', linewidth=2)  # Third arm
    
    # Configure graph
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect('equal')
    ax.set_title(f"Percolation Experiment with Stars (p={probability})")
    ax.set_xlabel("Width")
    ax.set_ylabel("Height")
    plt.grid(True)
    plt.show()

def main():
    """
    Main function to run the electrical percolation simulation using stars.
    """
    print("Electrical Percolation Simulation Using Stars")
    print("============================================")
    
    # Example usage
    width, height = 10, 10
    
    # Single experiment visualization
    print("\nRunning single experiment visualization...")
    visualize_experiment(width=width, height=height, probability=0.4)
    
    # Multiple experiments
    print("\nRunning multiple experiments...")
    num_experiments = 10  # Reduced for faster execution
    results = run_simulation_and_collect_data(width, height, num_experiments)
    plot_all_simulations(results, num_experiments)
    
    # Test percolation detection
    print("\nTesting percolation detection...")
    stars = generate_stars(width, height, probability=0.5)
    clusters = cluster_stars(stars)
    percolating_clusters = [
        cluster for cluster in clusters if is_percolating_cluster(cluster, width, height)
    ]
    
    print(f"Total clusters: {len(clusters)}")
    print(f"Percolating clusters: {len(percolating_clusters)}")
    
    for i, cluster in enumerate(percolating_clusters):
        resistance = calculate_cluster_resistance(cluster)
        print(f"Percolating Cluster {i + 1}: Resistance = {resistance:.2e} Ohms")

if __name__ == "__main__":
    main()