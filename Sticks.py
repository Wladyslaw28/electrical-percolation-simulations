"""
Electrical Percolation Simulation Using Sticks
============================================

This module simulates electrical percolation in a 2D space using randomly placed sticks.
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

def is_percolating_cluster(cluster: List[Tuple[float, float, float, float]], 
                           width: float, height: float) -> bool:
    """
    Check if a cluster percolates from left to right boundary.
    
    Args:
        cluster: List of sticks represented as (x1, y1, x2, y2)
        width: Width of the simulation space
        height: Height of the simulation space
        
    Returns:
        bool: True if cluster percolates, False otherwise
    """
    touches_left = False
    touches_right = False
    for stick in cluster:
        x1, y1, x2, y2 = stick
        # Check if stick touches left or right boundary
        if x1 <= 0 or x2 <= 0:
            touches_left = True
        if x1 >= width or x2 >= width:
            touches_right = True

        # If cluster touches both boundaries
        if touches_left and touches_right:
            return True
    return False

def determine_connection_type(cluster: List[Tuple[float, float, float, float]]) -> str:
    """
    Determine the connection type of a cluster (series, parallel, or combined).
    
    Args:
        cluster: List of sticks represented as (x1, y1, x2, y2)
        
    Returns:
        str: Connection type - 'послідовне' (series), 'паралельне' (parallel), or 'комбіноване' (combined)
    """
    # Create connection graph
    adjacency_list = defaultdict(list)
    for i, stick1 in enumerate(cluster):
        for j, stick2 in enumerate(cluster):
            if i != j and sticks_intersect(stick1, stick2):
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    # Check connection type
    degrees = [len(neighbors) for neighbors in adjacency_list.values()]
    
    if all(d == 2 for d in degrees):  # All vertices have two connections
        return "послідовне"
    elif any(d > 2 for d in degrees):  # Vertices with more than two connections
        return "паралельне"
    else:
        return "комбіноване"

def calculate_cluster_resistance_with_type(cluster: List[Tuple[float, float, float, float]], 
                                        current: float = 1e-5, time: float = 1, 
                                        mass: float = 1e-12, heat_capacity: float = 700, 
                                        alpha: float = 0.001, gamma: float = 1, 
                                        barrier_energy: float = 1, 
                                        thermal_expansion_coefficient: float = 1e-5) -> float:
    """
    Calculate cluster resistance considering connection type.
    
    Args:
        cluster: List of sticks in the cluster
        current: Current through sticks (A)
        time: Current passage time (s)
        mass: Mass of stick (kg)
        heat_capacity: Material heat capacity (J/(kg·K))
        alpha: Temperature resistance coefficient (K^-1)
        gamma: Coefficient dependent on electron mass and barrier energy
        barrier_energy: Barrier energy
        thermal_expansion_coefficient: Material thermal expansion coefficient
        
    Returns:
        float: Total cluster resistance (Ohms)
    """
    graph = build_cluster_graph(cluster)
    total_resistance = calculate_cluster_resistance(cluster, graph, current, time, mass, 
                                                  heat_capacity, alpha, gamma, 
                                                  barrier_energy, thermal_expansion_coefficient)
    return total_resistance

def sticks_intersect(stick1: Tuple[float, float, float, float], 
                      stick2: Tuple[float, float, float, float]) -> bool:
    """
    Check if two sticks intersect using computational geometry.
    
    Args:
        stick1: First stick as (x1, y1, x2, y2)
        stick2: Second stick as (x3, y3, x4, y4)
        
    Returns:
        bool: True if sticks intersect, False otherwise
    """
    x1, y1, x2, y2 = stick1
    x3, y3, x4, y4 = stick2

    def ccw(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float]) -> bool:
        return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])

    return ccw((x1, y1), (x3, y3), (x4, y4)) != ccw((x2, y2), (x3, y3), (x4, y4)) and ccw((x1, y1), (x2, y2), (x3, y3)) != ccw((x1, y1), (x2, y2), (x4, y4))

def generate_sticks(width: float, height: float, probability: float, 
                     stick_length: float = 1.0) -> List[Tuple[float, float, float, float]]:
    """
    Generate random sticks on a 2D field.
    
    Args:
        width: Width of the field
        height: Height of the field
        probability: Probability density for stick generation
        stick_length: Fixed length of each stick (default 1.0 nm)
        
    Returns:
        List of sticks as (x1, y1, x2, y2) tuples
    """
    sticks = []
    num_sticks = int(width * height * probability)
    for _ in range(num_sticks):
        x1, y1 = np.random.uniform(0, width), np.random.uniform(0, height)
        angle = np.random.uniform(0, 2 * np.pi)
        x2, y2 = x1 + np.cos(angle) * stick_length, y1 + np.sin(angle) * stick_length
        sticks.append((x1, y1, x2, y2))
    return sticks

def cluster_sticks(sticks: List[Tuple[float, float, float, float]]) -> List[List[Tuple[float, float, float, float]]]:
    """
    Group sticks into clusters based on intersection.
    
    Args:
        sticks: List of sticks to cluster
        
    Returns:
        List of clusters, where each cluster is a list of intersecting sticks
    """
    adjacency_list = defaultdict(list)
    for i, stick1 in enumerate(sticks):
        for j, stick2 in enumerate(sticks):
            if i != j and sticks_intersect(stick1, stick2):
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    visited = set()
    clusters = []

    def dfs(node: int, cluster: List[Tuple[float, float, float, float]]) -> None:
        visited.add(node)
        cluster.append(sticks[node])
        for neighbor in adjacency_list[node]:
            if neighbor not in visited:
                dfs(neighbor, cluster)

    for i in range(len(sticks)):
        if i not in visited:
            cluster = []
            dfs(i, cluster)
            clusters.append(cluster)

    return clusters

def calculate_cluster_resistance(cluster: List[Tuple[float, float, float, float]], 
                                graph: Dict[Any, List[Any]],
                                current: float = 1e-5, time: float = 1, 
                                mass: float = 1e-12, heat_capacity: float = 700, 
                                alpha: float = 0.001, gamma: float = 1, 
                                barrier_energy: float = 1, 
                                thermal_expansion_coefficient: float = 1e-5) -> float:
    """
    Calculate total resistance of a cluster considering thermal effects and quantum tunneling.
    
    Args:
        cluster: List of sticks in the cluster
        graph: Graph representation of the cluster
        current: Current through sticks (A)
        time: Current passage time (s)
        mass: Mass of stick (kg)
        heat_capacity: Material heat capacity (J/(kg·K))
        alpha: Temperature resistance coefficient (K^-1)
        gamma: Coefficient dependent on electron mass and barrier energy
        barrier_energy: Barrier energy
        thermal_expansion_coefficient: Material thermal expansion coefficient
        
    Returns:
        float: Total cluster resistance (Ohms)
    """
    resistance_per_nm = 1e-14  # Resistance per nanometer

    # Calculate stick resistances and tunneling probabilities
    stick_resistances = []
    tunneling_probabilities = []
    
    for stick in cluster:
        x1, y1, x2, y2 = stick
        length = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

        # Initial resistance
        R0 = length * resistance_per_nm

        # Joule heating
        Q = current**2 * R0 * time
        delta_T = Q / (mass * heat_capacity)

        # Updated resistance with heating
        R_updated = R0 * (1 + alpha * delta_T)

        # Reduced barrier energy due to heating
        barrier_energy_updated = barrier_energy * (1 - delta_T / 1000)

        # Tunneling probability
        tunneling_probability = np.exp(-2 * gamma * length * barrier_energy_updated)
        tunneling_probabilities.append(tunneling_probability)

        # Thermal expansion
        length_updated = length * (1 + thermal_expansion_coefficient * delta_T)
        R_updated = length_updated * resistance_per_nm

        stick_resistances.append(R_updated)
        
    if len(stick_resistances) == 1:
        return stick_resistances[0]

    # Calculate total resistance based on connection type
    connection_type = determine_connection_type(cluster)
    
    if connection_type == "послідовне":
        total_resistance = sum(stick_resistances)
    elif connection_type == "паралельне":
        total_resistance = 1 / sum(1 / r for r in stick_resistances)
    else:  # комбіноване
        total_resistance = sum(stick_resistances)  # Simplified case
        
    # Apply tunneling correction
    if tunneling_probabilities:
        tunneling_correction = 1 - np.prod(1 - np.array(tunneling_probabilities) * time)
        if tunneling_correction > 0:
            total_resistance /= tunneling_correction
            
    return total_resistance

def calculate_volume_percentage(sticks: List[Tuple[float, float, float, float]], 
                              width: float, height: float) -> float:
    """
    Calculate the volume percentage of sticks in the space.

    Args:
        sticks: List of sticks in the space
        width: Width of the space
        height: Height of the space

    Returns:
        float: Volume percentage of sticks in the space
    """
    total_area = width * height
    occupied_area = 0
    
    for stick in sticks:
        x1, y1, x2, y2 = stick
        length = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
        occupied_area += length

    volume_percentage = (occupied_area / total_area) * 100
    return volume_percentage

def build_cluster_graph(cluster: List[Tuple[float, float, float, float]]) -> Dict[Tuple[float, float], List[Tuple[int, Tuple[float, float]]]]:
    """
    Build a graph representation of a cluster.
    
    Args:
        cluster: List of sticks in the cluster
        
    Returns:
        Graph representation as adjacency list
    """
    graph = defaultdict(list)
    for i, stick in enumerate(cluster):
        x1, y1, x2, y2 = stick
        graph[(x1, y1)].append((i, (x2, y2)))
        graph[(x2, y2)].append((i, (x1, y1)))
    return graph

def split_into_subgraphs(graph: Dict[Any, List[Any]]) -> List[Dict[Any, List[Any]]]:
    """
    Split graph into subgraphs based on critical nodes.
    
    Args:
        graph: Graph representation
        
    Returns:
        List of subgraphs
    """
    critical_nodes = {node for node, neighbors in graph.items() if len(neighbors) > 2}

    def iterative_dfs(start_node: Any) -> Dict[Any, List[Any]]:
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
                    subgraph[neighbor_node].append((neighbor[0], current))

        return subgraph

    subgraphs = []
    visited = set()

    for node in list(graph.keys()):
        if node not in visited and node not in critical_nodes:
            subgraph = iterative_dfs(node)
            subgraphs.append(subgraph)

    return subgraphs

def calculate_total_conductivity(clusters: List[List[Tuple[float, float, float, float]]], 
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
            graph = build_cluster_graph(cluster)
            cluster_resistance = calculate_cluster_resistance(cluster, graph, current, time, 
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

        for probability in np.arange(0, 100.5, 0.5):
            probability /= 100  # Convert to fractional value
            sticks = generate_sticks(width, height, probability)
            clusters = cluster_sticks(sticks)

            # Calculate volume percentage
            volume_percentage = calculate_volume_percentage(sticks, width, height)
            volume_percentages.append(volume_percentage)

            # Calculate conductivity
            total_conductivity = calculate_total_conductivity(clusters)
            conductivities.append(total_conductivity)

        results.append((volume_percentages, conductivities))

    return results

def plot_all_simulations(results: List[Tuple[List[float], List[float]]], num_experiments: int) -> None:
    """
    Plot all simulation results on a single graph.
    
    Args:
        results: List of simulation results
        num_experiments: Number of experiments
    """
    plt.figure(figsize=(12, 8))

    for simulation_id, (volume_percentages, conductivities) in enumerate(results, start=1):
        plt.plot(volume_percentages, conductivities, label=f'Simulation {simulation_id}', alpha=0.6)
    plt.xlabel('Volume Percentage (%)')
    plt.ylabel('Conductivity (S)')
    plt.title(f'Conductivity vs Volume Percentage for {num_experiments} Simulations')
    plt.legend(fontsize='small', ncol=2, loc='upper left', bbox_to_anchor=(1, 1))
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def visualize_experiment(width: float = 10, height: float = 10, probability: float = 0.5) -> None:
    """
    Visualize an experiment with stick generation and clustering.

    Args:
        width: Width of the field
        height: Height of the field
        probability: Probability of stick generation
    """
    sticks = generate_sticks(width, height, probability)
    clusters = cluster_sticks(sticks)
    
    plt.figure(figsize=(8, 8))
    colors = plt.cm.hsv(np.linspace(0, 1, len(clusters)))
    
    for i, cluster in enumerate(clusters):
        color = colors[i]
        for stick in cluster:
            x1, y1, x2, y2 = stick
            plt.plot([x1, x2], [y1, y2], color=color, linewidth=2)
    
    plt.gca().add_patch(Rectangle((0, 0), width, height, edgecolor='black', facecolor='none', linewidth=2))
    plt.title(f"Experiment with probability {probability} and field {width}x{height}")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.xlim(0, width)
    plt.ylim(0, height)
    plt.grid(True)
    plt.show()

def main():
    """
    Main function to run the electrical percolation simulation.
    """
    print("Electrical Percolation Simulation Using Sticks")
    print("=============================================")
    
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
    sticks = generate_sticks(width, height, probability=0.5)
    clusters = cluster_sticks(sticks)
    percolating_clusters = [
        cluster for cluster in clusters if is_percolating_cluster(cluster, width, height)
    ]
    
    print(f"Total clusters: {len(clusters)}")
    print(f"Percolating clusters: {len(percolating_clusters)}")
    
    for i, cluster in enumerate(percolating_clusters):
        resistance = calculate_cluster_resistance_with_type(cluster)
        print(f"Percolating Cluster {i + 1}: Resistance = {resistance:.2e} Ohms")

if __name__ == "__main__":
    main()