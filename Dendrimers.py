"""
Electrical Percolation Simulation Using Dendrimers
==============================================

This module simulates electrical percolation in a 2D space using randomly placed dendrimers
(tree-like structures). It calculates cluster formation, percolation properties, and electrical 
resistance considering thermal effects and quantum tunneling.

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
import sys
from matplotlib import colormaps
from openpyxl import Workbook
from typing import List, Tuple, Dict, Any, Optional

def is_percolating_cluster(cluster: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]], 
                           width: float, height: float) -> bool:
    """
    Check if a cluster of dendrimers percolates from left to right boundary.
    
    Args:
        cluster: List of dendrimers represented as (nodes, edges)
        width: Width of the simulation space
        height: Height of the simulation space
        
    Returns:
        bool: True if cluster percolates, False otherwise
    """
    touches_left = False
    touches_right = False
    for dendrimer in cluster:
        nodes, edges = dendrimer
        for node in nodes:
            x, y = node
            # Check if dendrimer touches left or right boundary
            if x <= 0:
                touches_left = True
            if x >= width:
                touches_right = True

        # If cluster touches both boundaries
        if touches_left and touches_right:
            return True
    return False

def cluster_dendrimers(dendrimers: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]]) -> List[List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]]]:
    """
    Group dendrimers into clusters based on intersection.
    
    Args:
        dendrimers: List of dendrimers, where each dendrimer is represented as (nodes, edges)
        
    Returns:
        List of clusters, where each cluster is a list of intersecting dendrimers
    """
    clusters = []
    for dendrimer in dendrimers:
        found_cluster = False
        for cluster in clusters:
            for other_dendrimer in cluster:
                if dendrimers_intersect(dendrimer, other_dendrimer):
                    cluster.append(dendrimer)
                    found_cluster = True
                    break
            if found_cluster:
                break
        if not found_cluster:
            clusters.append([dendrimer])

    # Merge clusters that intersect each other
    for i in range(len(clusters)):
        for j in range(i+1, len(clusters)):
            if clusters_intersect(clusters[i], clusters[j]):
                clusters[i] += clusters[j]
                clusters.pop(j)
                break

    return clusters

def dendrimers_intersect(dendrimer1: Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]], 
                            dendrimer2: Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]) -> bool:
    """
    Check if two dendrimers intersect.
    
    Args:
        dendrimer1: First dendrimer as (nodes, edges)
        dendrimer2: Second dendrimer as (nodes, edges)
        
    Returns:
        bool: True if dendrimers intersect, False otherwise
    """
    nodes1, edges1 = dendrimer1
    nodes2, edges2 = dendrimer2
    
    # Check edge intersection
    for edge1 in edges1:
        for edge2 in edges2:
            if edges_intersect(edge1, edge2):
                return True
    return False

def edges_intersect(edge1: Tuple[Tuple[float, float], Tuple[float, float]], 
                    edge2: Tuple[Tuple[float, float], Tuple[float, float]]) -> bool:
    """
    Check if two edges intersect using computational geometry.
    
    Args:
        edge1: First edge as ((x1, y1), (x2, y2))
        edge2: Second edge as ((x3, y3), (x4, y4))
        
    Returns:
        bool: True if edges intersect, False otherwise
    """
    x1, y1 = edge1[0]
    x2, y2 = edge1[1]
    x3, y3 = edge2[0]
    x4, y4 = edge2[1]
    
    # Check intersection of two line segments
    def ccw(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float]) -> bool:
        return (C[1]-A[1]) * (B[0]-A[0]) > (B[1]-A[1]) * (C[0]-A[0])
    
    return ccw((x1, y1), (x3, y3), (x4, y4)) != ccw((x2, y2), (x3, y3), (x4, y4)) and ccw((x1, y1), (x2, y2), (x3, y3)) != ccw((x1, y1), (x2, y2), (x4, y4))

def clusters_intersect(cluster1: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]], 
                         cluster2: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]]) -> bool:
    """
    Check if two clusters intersect.
    
    Args:
        cluster1: First cluster as list of dendrimers
        cluster2: Second cluster as list of dendrimers
        
    Returns:
        bool: True if clusters intersect, False otherwise
    """
    for dendrimer1 in cluster1:
        for dendrimer2 in cluster2:
            if dendrimers_intersect(dendrimer1, dendrimer2):
                return True
    return False

def split_into_subgraphs(graph):
    from collections import defaultdict, deque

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

def visualize_dendrimers(dendrimers: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]]) -> None:
    """
    Visualize dendrimers with different colors for clusters.

    Args:
        dendrimers: List of dendrimers, where each dendrimer is represented as (nodes, edges)
    """
    plt.figure(figsize=(8, 8))
    ax = plt.gca()

    clusters = cluster_dendrimers(dendrimers)
    colors = plt.cm.rainbow(np.linspace(0, 1, len(clusters)))

    for i, cluster in enumerate(clusters):
        for dendrimer in cluster:
            nodes, edges = dendrimer
            for edge in edges:
                x_values = [edge[0][0], edge[1][0]]
                y_values = [edge[0][1], edge[1][1]]
                ax.plot(x_values, y_values, color=colors[i], alpha=0.5)

    ax.set_title("Visualization of Dendrimers with Cluster Colors")
    ax.set_xlabel("Width")
    ax.set_ylabel("Height")
    plt.grid(True)
    plt.show()

def generate_dendrimers(width: float, height: float, probability: float, 
                       max_branches: int = 5, branch_length: float = 1.0) -> List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]]:
    """
    Generate dendrimers with specified probability.

    Args:
        width: Width of the field
        height: Height of the field
        probability: Probability of dendrimer generation
        max_branches: Maximum number of branches per dendrimer
        branch_length: Maximum length of each branch

    Returns:
        List of dendrimers as (nodes, edges) tuples
    """
    dendrimers = []
    num_dendrimers = int(width * height * probability)
    
    for _ in range(num_dendrimers):
        # Starting point of dendrimer
        x, y = np.random.uniform(0, width), np.random.uniform(0, height)
        
        # Generate tree structure (dendrimer)
        nodes = [(x, y)]  # Root node
        edges = []  # Edges between nodes
        
        # Add child nodes (branches)
        num_branches = np.random.randint(2, max_branches + 1)
        for _ in range(num_branches):
            # Choose random parent node from existing nodes
            parent_index = np.random.choice(len(nodes))
            parent = nodes[parent_index]
            
            # Generate child node
            child_x = parent[0] + np.random.uniform(-branch_length, branch_length)
            child_y = parent[1] + np.random.uniform(-branch_length, branch_length)
            child = (child_x, child_y)
            nodes.append(child)
            edges.append((parent, child))
        
        dendrimers.append((nodes, edges))
    
    return dendrimers

def determine_connection_type(cluster: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]]) -> str:
    """
    Determine the connection type of a cluster (series, parallel, or combined).
    
    Args:
        cluster: List of dendrimers in the cluster
        
    Returns:
        str: Connection type - 'послідовне' (series), 'паралельне' (parallel), or 'комбіноване' (combined)
    """
    adjacency_list = defaultdict(list)
    for i, dendrimer1 in enumerate(cluster):
        for j, dendrimer2 in enumerate(cluster):
            if i != j and dendrimers_intersect(dendrimer1, dendrimer2):
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    degrees = [len(neighbors) for neighbors in adjacency_list.values()]
    
    if all(d == 2 for d in degrees):  # All vertices have two connections
        return "послідовне"
    elif any(d > 2 for d in degrees):  # Vertices with more than two connections
        return "паралельне"
    else:
        return "комбіноване"

def calculate_cluster_resistance(cluster: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]], 
                                 current: float = 1e-5, time: float = 1, mass: float = 1e-12, 
                                 heat_capacity: float = 700, alpha: float = 0.001, gamma: float = 1, 
                                 barrier_energy: float = 1) -> float:
    """
    Calculate total resistance of a cluster considering thermal effects and quantum tunneling.
    
    Args:
        cluster: List of dendrimers in the cluster
        current: Current through dendrimers (A)
        time: Current passage time (s)
        mass: Mass of dendrimer (kg)
        heat_capacity: Material heat capacity (J/(kg·K))
        alpha: Temperature resistance coefficient (K^-1)
        gamma: Coefficient dependent on electron mass and barrier energy
        barrier_energy: Barrier energy
        
    Returns:
        float: Total cluster resistance (Ohms)
    """
    resistance_per_nm = 1e-14  # Resistance per nanometer

    # Calculate dendrimer edge resistances and tunneling probabilities
    edge_resistances = []
    tunneling_probabilities = []
    
    for dendrimer in cluster:
        nodes, edges = dendrimer
        for edge in edges:
            x1, y1 = edge[0]
            x2, y2 = edge[1]

            # Edge length
            length = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

            # Initial edge resistance
            R0 = length * resistance_per_nm

            # Joule heating
            Q = current**2 * R0 * time
            delta_T = Q / (mass * heat_capacity)

            # Updated resistance with heating
            R_updated = R0 * (1 + alpha * delta_T)

            # Tunneling probability
            tunneling_probability = np.exp(-2 * gamma * length * barrier_energy)
            tunneling_probabilities.append(tunneling_probability)

            edge_resistances.append(R_updated)

    if len(edge_resistances) == 0:
        return 0
    if len(edge_resistances) == 1:
        return edge_resistances[0]

    # Calculate total resistance based on connection type
    connection_type = determine_connection_type(cluster)
    
    if connection_type == "послідовне":
        total_resistance = sum(edge_resistances)
    elif connection_type == "паралельне":
        total_resistance = 1 / sum(1 / r for r in edge_resistances if r != 0)
    else:  # комбіноване
        total_resistance = sum(edge_resistances)  # Simplified case
        
    # Apply tunneling correction
    if tunneling_probabilities:
        tunneling_correction = 1 - np.prod(1 - np.array(tunneling_probabilities) * time)
        if tunneling_correction > 0:
            total_resistance /= tunneling_correction
            
    return total_resistance

def calculate_volume_percentage(dendrimers: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]], 
                              width: float, height: float) -> float:
    """
    Calculate the volume percentage of dendrimers in the space.

    Args:
        dendrimers: List of dendrimers in the space
        width: Width of the space
        height: Height of the space

    Returns:
        float: Volume percentage of dendrimers in the space
    """
    total_area = width * height
    total_dendrimers_area = 0

    for dendrimer in dendrimers:
        nodes, edges = dendrimer
        for edge in edges:
            x1, y1 = edge[0]
            x2, y2 = edge[1]
            # Calculate area of bounding rectangle for each edge
            area = abs((x2 - x1) * (y2 - y1))
            total_dendrimers_area += area

    volume_percentage = (total_dendrimers_area / total_area) * 100
    return volume_percentage

def build_cluster_graph(cluster: List[Tuple[List[Tuple[float, float]], List[Tuple[Tuple[float, float], Tuple[float, float]]]]]) -> Dict[Tuple[float, float], List[Tuple[float, float]]]:
    """
    Build a graph representation of a dendrimer cluster.
    
    Args:
        cluster: List of dendrimers in the cluster
        
    Returns:
        Graph representation as adjacency list
    """
    graph = defaultdict(list)
    for dendrimer in cluster:
        nodes, edges = dendrimer
        for edge in edges:
            node1, node2 = edge
            graph[node1].append(node2)
            graph[node2].append(node1)
    return graph

def plot_all_simulations(results: List[Tuple[List[float], List[float]]], num_experiments: int, excel_filename: str = "dendrimer_simulation_results.xlsx") -> None:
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
    plt.title(f'Conductivity vs Volume Percentage for {num_experiments} Simulations (Dendrimers)')
    plt.legend(fontsize='small', ncol=2, loc='upper left', bbox_to_anchor=(1, 1))
    plt.grid(True)
    plt.tight_layout()
    
    # Save graph
    plt.savefig("dendrimer_simulation_plot.png", dpi=300, bbox_inches='tight')
    plt.show()
    
    # Save Excel file
    wb.save(excel_filename)
    print(f"Data saved to file: {excel_filename}")

def visualize_experiment(width: float = 10, height: float = 10, probability: float = 0.3) -> None:
    """
    Visualize an experiment with dendrimers.

    Args:
        width: Width of the field
        height: Height of the field
        probability: Probability of dendrimer generation
    """
    dendrimers = generate_dendrimers(width, height, probability)
    clusters = cluster_dendrimers(dendrimers)
    percolating_clusters = [cluster for cluster in clusters if is_percolating_cluster(cluster, width, height)]
    
    plt.figure(figsize=(8, 8))
    ax = plt.gca()
    
    # Display all dendrimers with colors
    colors = plt.cm.rainbow(np.linspace(0, 1, len(clusters)))
    for i, cluster in enumerate(clusters):
        for dendrimer in cluster:
            nodes, edges = dendrimer
            for edge in edges:
                x_values = [edge[0][0], edge[1][0]]
                y_values = [edge[0][1], edge[1][1]]
                ax.plot(x_values, y_values, color=colors[i], alpha=0.5)
    
    # Display percolating clusters with thicker lines
    for cluster in percolating_clusters:
        for dendrimer in cluster:
            nodes, edges = dendrimer
            for edge in edges:
                x_values = [edge[0][0], edge[1][0]]
                y_values = [edge[0][1], edge[1][1]]
                ax.plot(x_values, y_values, color='black', linewidth=2)
    
    # Configure graph
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect('equal')
    ax.set_title(f"Percolation Experiment with Dendrimers (p={probability})")
    ax.set_xlabel("Width")
    ax.set_ylabel("Height")
    plt.grid(True)
    plt.show()

def main():
    """
    Main function to run the electrical percolation simulation using dendrimers.
    """
    print("Electrical Percolation Simulation Using Dendrimers")
    print("===============================================")
    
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
    dendrimers = generate_dendrimers(width, height, probability=0.5)
    clusters = cluster_dendrimers(dendrimers)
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