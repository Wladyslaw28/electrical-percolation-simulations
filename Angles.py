"""
Electrical Percolation Simulation Using Right Angles
==================================================

This module simulates electrical percolation in a 2D space using randomly placed right angles.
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

def is_percolating_cluster(cluster: List[Tuple[float, float, float, float, float, float]], 
                           width: float, height: float) -> bool:
    """
    Check if a cluster of right angles percolates from left to right boundary.
    
    Args:
        cluster: List of right angles represented as (x1, y1, x2, y2, x3, y3)
        width: Width of the simulation space
        height: Height of the simulation space
        
    Returns:
        bool: True if cluster percolates, False otherwise
    """
    touches_left = False
    touches_right = False
    for angle in cluster:
        x1, y1, x2, y2, x3, y3 = angle
        # Check if angle touches left or right boundary
        if x1 <= 0 or x2 <= 0 or x3 <= 0:
            touches_left = True
        if x1 >= width or x2 >= width or x3 >= width:
            touches_right = True

        # If cluster touches both boundaries
        if touches_left and touches_right:
            return True
    return False

def angles_intersect(angle1: Tuple[float, float, float, float, float, float], 
                     angle2: Tuple[float, float, float, float, float, float]) -> bool:
    """
    Check if two right angles intersect using computational geometry.
    
    Args:
        angle1: First angle as (x1, y1, x2, y2, x3, y3)
        angle2: Second angle as (x4, y4, x5, y5, x6, y6)
        
    Returns:
        bool: True if angles intersect, False otherwise
    """
    x1, y1, x2, y2, x3, y3 = angle1
    x4, y4, x5, y5, x6, y6 = angle2

    def ccw(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float]) -> bool:
        return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])

    def segment_intersect(A: Tuple[float, float], B: Tuple[float, float], 
                         C: Tuple[float, float], D: Tuple[float, float]) -> bool:
        return ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D)

    # Check if any sides of the angles intersect
    return (
        segment_intersect((x1, y1), (x2, y2), (x4, y4), (x5, y5)) or
        segment_intersect((x1, y1), (x2, y2), (x5, y5), (x6, y6)) or
        segment_intersect((x2, y2), (x3, y3), (x4, y4), (x5, y5)) or
        segment_intersect((x2, y2), (x3, y3), (x5, y5), (x6, y6)) or
        segment_intersect((x1, y1), (x3, y3), (x4, y4), (x5, y5)) or
        segment_intersect((x1, y1), (x3, y3), (x5, y5), (x6, y6))
    )

def split_into_subgraphs(graph: Dict[Any, List[Any]]) -> List[Dict[Any, List[Any]]]:
    from collections import defaultdict, deque

    # Identify nodes with high degree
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

def generate_angles(width: float, height: float, probability: float, 
                   angle_length: float = 1.0) -> List[Tuple[float, float, float, float, float, float]]:
    """
    Generate 90-degree right angles with specified probability.

    Args:
        width: Width of the field
        height: Height of the field
        probability: Probability of angle generation
        angle_length: Length of each angle side (default 1.0 nm)

    Returns:
        List of angles as (x1, y1, x2, y2, x3, y3) tuples
    """
    angles = []
    num_angles = int(width * height * probability)
    
    for _ in range(num_angles):
        # Starting point of angle
        x1, y1 = np.random.uniform(0, width), np.random.uniform(0, height)
        
        # Random direction (0 to 360 degrees)
        angle = np.random.uniform(0, 360)
        
        # Calculate endpoints of angle sides
        x2, y2 = x1 + angle_length * np.cos(np.radians(angle)), y1 + angle_length * np.sin(np.radians(angle))
        x3, y3 = x1 + angle_length * np.cos(np.radians(angle + 90)), y1 + angle_length * np.sin(np.radians(angle + 90))
        
        angles.append((x1, y1, x2, y2, x3, y3))
    return angles

def cluster_angles(angles: List[Tuple[float, float, float, float, float, float]]) -> List[List[Tuple[float, float, float, float, float, float]]]:
    """
    Group angles into clusters based on intersection.
    
    Args:
        angles: List of angles to cluster
        
    Returns:
        List of clusters, where each cluster is a list of intersecting angles
    """
    adjacency_list = defaultdict(list)
    for i, angle1 in enumerate(angles):
        for j, angle2 in enumerate(angles):
            if i != j and angles_intersect(angle1, angle2):
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    visited = set()
    clusters = []

    def dfs(node: int, cluster: List[Tuple[float, float, float, float, float, float]]) -> None:
        visited.add(node)
        cluster.append(angles[node])
        for neighbor in adjacency_list[node]:
            if neighbor not in visited:
                dfs(neighbor, cluster)

    for i in range(len(angles)):
        if i not in visited:
            cluster = []
            dfs(i, cluster)
            clusters.append(cluster)

    return clusters

def determine_connection_type(cluster: List[Tuple[float, float, float, float, float, float]]) -> str:
    """
    Determine the connection type of a cluster (series, parallel, or combined).
    
    Args:
        cluster: List of angles represented as (x1, y1, x2, y2, x3, y3)
        
    Returns:
        str: Connection type - 'послідовне' (series), 'паралельне' (parallel), or 'комбіноване' (combined)
    """
    adjacency_list = defaultdict(list)
    for i, angle1 in enumerate(cluster):
        for j, angle2 in enumerate(cluster):
            if i != j and angles_intersect(angle1, angle2):
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    degrees = [len(neighbors) for neighbors in adjacency_list.values()]
    
    if all(d == 2 for d in degrees):  # All vertices have two connections
        return "послідовне"
    elif any(d > 2 for d in degrees):  # Vertices with more than two connections
        return "паралельне"
    else:
        return "комбіноване"

def calculate_cluster_resistance(cluster: List[Tuple[float, float, float, float, float, float]], 
                                current: float = 1e-5, time: float = 1, 
                                mass: float = 1e-12, heat_capacity: float = 700, 
                                alpha: float = 0.001, gamma: float = 1, 
                                barrier_energy: float = 1) -> float:
    """
    Calculate total resistance of a cluster considering thermal effects and quantum tunneling.
    
    Args:
        cluster: List of angles in the cluster
        current: Current through angles (A)
        time: Current passage time (s)
        mass: Mass of angle (kg)
        heat_capacity: Material heat capacity (J/(kg·K))
        alpha: Temperature resistance coefficient (K^-1)
        gamma: Coefficient dependent on electron mass and barrier energy
        barrier_energy: Barrier energy
        
    Returns:
        float: Total cluster resistance (Ohms)
    """
    resistance_per_nm = 1e-14  # Resistance per nanometer

    # Calculate angle side resistances and tunneling probabilities
    side_resistances = []
    tunneling_probabilities = []
    
    for angle in cluster:
        x1, y1, x2, y2, x3, y3 = angle
        length1 = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
        length2 = np.sqrt((x3 - x2) ** 2 + (y3 - y2) ** 2)

        # Initial resistance for each side
        R0_1 = length1 * resistance_per_nm
        R0_2 = length2 * resistance_per_nm

        # Joule heating
        Q1 = current**2 * R0_1 * time
        Q2 = current**2 * R0_2 * time
        delta_T1 = Q1 / (mass * heat_capacity)
        delta_T2 = Q2 / (mass * heat_capacity)

        # Updated resistance with heating
        R_updated1 = R0_1 * (1 + alpha * delta_T1)
        R_updated2 = R0_2 * (1 + alpha * delta_T2)

        # Tunneling probability
        tunneling_probability1 = np.exp(-2 * gamma * length1 * barrier_energy)
        tunneling_probability2 = np.exp(-2 * gamma * length2 * barrier_energy)
        tunneling_probabilities.extend([tunneling_probability1, tunneling_probability2])

        side_resistances.extend([R_updated1, R_updated2])
        
    if len(side_resistances) == 0:
        return 0
    if len(side_resistances) == 1:
        return side_resistances[0]

    # Calculate total resistance based on connection type
    connection_type = determine_connection_type(cluster)
    
    if connection_type == "послідовне":
        total_resistance = sum(side_resistances)
    elif connection_type == "паралельне":
        total_resistance = 1 / sum(1 / r for r in side_resistances if r != 0)
    else:  # комбіноване
        total_resistance = sum(side_resistances)  # Simplified case
        
    # Apply tunneling correction
    if tunneling_probabilities:
        tunneling_correction = 1 - np.prod(1 - np.array(tunneling_probabilities) * time)
        if tunneling_correction > 0:
            total_resistance /= tunneling_correction
            
    return total_resistance

def calculate_volume_percentage(angles: List[Tuple[float, float, float, float, float, float]], 
                              width: float, height: float) -> float:
    """
    Calculate the volume percentage of angles in the space.

    Args:
        angles: List of angles in the space
        width: Width of the space
        height: Height of the space

    Returns:
        float: Volume percentage of angles in the space
    """
    total_area = width * height
    occupied_area = 0

    for angle in angles:
        x1, y1, x2, y2, x3, y3 = angle
        # Calculate triangle area using coordinate formula
        area = abs((x1*(y2 - y3) + x2*(y3 - y1) + x3*(y1 - y2)) / 2)
        occupied_area += area

    volume_percentage = (occupied_area / total_area) * 100
    return volume_percentage

def build_cluster_graph(cluster: List[Tuple[float, float, float, float, float, float]]) -> Dict[Tuple[float, float], List[Tuple[float, float]]]:
    """
    Build a graph representation of a cluster.
    
    Args:
        cluster: List of angles in the cluster
        
    Returns:
        Graph representation as adjacency list
    """
    graph = defaultdict(list)
    for angle in cluster:
        x1, y1, x2, y2, x3, y3 = angle
        graph[(x1, y1)].append((x2, y2))
        graph[(x2, y2)].append((x1, y1))
        graph[(x2, y2)].append((x3, y3))
        graph[(x3, y3)].append((x2, y2))
    return graph

def calculate_total_conductivity(clusters: List[List[Tuple[float, float, float, float, float, float]]], 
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
            angles = generate_angles(width, height, probability)
            clusters = cluster_angles(angles)

            # Calculate volume percentage
            volume_percentage = calculate_volume_percentage(angles, width, height)
            volume_percentages.append(volume_percentage)

            # Calculate conductivity
            total_conductivity = calculate_total_conductivity(clusters)
            conductivities.append(total_conductivity)

        results.append((volume_percentages, conductivities))

    return results

def plot_all_simulations(results: List[Tuple[List[float], List[float]]], num_experiments: int, excel_filename: str = "angle_simulation_results.xlsx") -> None:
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
    plt.title(f'Conductivity vs Volume Percentage for {num_experiments} Simulations (Angles)')
    plt.legend(fontsize='small', ncol=2, loc='upper left', bbox_to_anchor=(1, 1))
    plt.grid(True)
    plt.tight_layout()
    
    # Save graph
    plt.savefig("angle_simulation_plot.png", dpi=300, bbox_inches='tight')
    plt.show()
    
    # Save Excel file
    wb.save(excel_filename)
    print(f"Data saved to file: {excel_filename}")

def visualize_experiment(width: float = 10, height: float = 10, probability: float = 0.3) -> None:
    """
    Visualize an experiment with 90-degree angles.

    Args:
        width: Width of the field
        height: Height of the field
        probability: Probability of angle generation
    """
    angles = generate_angles(width, height, probability)
    clusters = cluster_angles(angles)
    percolating_clusters = [cluster for cluster in clusters if is_percolating_cluster(cluster, width, height)]
    
    plt.figure(figsize=(8, 8))
    ax = plt.gca()
    
    # Display all angles with colors
    colors = plt.cm.rainbow(np.linspace(0, 1, len(clusters)))
    for i, cluster in enumerate(clusters):
        for angle in cluster:
            x1, y1, x2, y2, x3, y3 = angle
            ax.plot([x1, x2], [y1, y2], color=colors[i], alpha=0.5)  # First side of angle
            ax.plot([x1, x3], [y1, y3], color=colors[i], alpha=0.5)  # Second side of angle
    
    # Display percolating clusters with thicker lines
    for cluster in percolating_clusters:
        for angle in cluster:
            x1, y1, x2, y2, x3, y3 = angle
            ax.plot([x1, x2], [y1, y2], color='black', linewidth=2)  # First side of angle
            ax.plot([x1, x3], [y1, y3], color='black', linewidth=2)  # Second side of angle
    
    # Configure graph
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect('equal')
    ax.set_title(f"Percolation Experiment with Right Angles (p={probability})")
    ax.set_xlabel("Width")
    ax.set_ylabel("Height")
    plt.grid(True)
    plt.show()

def main():
    """
    Main function to run the electrical percolation simulation using right angles.
    """
    print("Electrical Percolation Simulation Using Right Angles")
    print("===================================================")
    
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
    angles = generate_angles(width, height, probability=0.5)
    clusters = cluster_angles(angles)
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