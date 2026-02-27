# Electrical Percolation Simulation Using Sticks

A Python simulation that models electrical percolation in a 2D space using randomly placed sticks. The program calculates cluster formation, percolation properties, and electrical resistance while considering thermal effects and quantum tunneling.

## Features

- **Stick Generation**: Randomly generates sticks on a 2D field with configurable probability
- **Cluster Analysis**: Groups intersecting sticks into clusters using graph algorithms
- **Percolation Detection**: Identifies clusters that span from left to right boundaries
- **Resistance Calculation**: Computes electrical resistance considering:
  - Thermal effects (Joule heating)
  - Quantum tunneling
  - Connection types (series, parallel, combined)
- **Visualization**: Provides graphical representation of experiments and results
- **Statistical Analysis**: Runs multiple experiments to analyze conductivity vs volume percentage

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd electrical-percolation-simulation
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the main simulation:
```bash
python percolation_simulation.py
```

### Example Code

```python
from percolation_simulation import (
    generate_sticks, cluster_sticks, is_percolating_cluster,
    calculate_cluster_resistance, visualize_experiment
)

# Generate sticks on a 10x10 field
sticks = generate_sticks(width=10, height=10, probability=0.5)

# Cluster the sticks
clusters = cluster_sticks(sticks)

# Check for percolating clusters
percolating = [
    cluster for cluster in clusters 
    if is_percolating_cluster(cluster, width=10, height=10)
]

# Calculate resistance
for cluster in percolating:
    resistance = calculate_cluster_resistance(cluster)
    print(f"Cluster resistance: {resistance:.2e} Ohms")

# Visualize the experiment
visualize_experiment(width=10, height=10, probability=0.5)
```

## Key Functions

### Core Functions
- `generate_sticks(width, height, probability)` - Generate random sticks
- `cluster_sticks(sticks)` - Group sticks into intersecting clusters
- `is_percolating_cluster(cluster, width, height)` - Check percolation
- `calculate_cluster_resistance(cluster, graph, ...)` - Calculate electrical resistance

### Visualization
- `visualize_experiment(width, height, probability)` - Show single experiment
- `plot_all_simulations(results, num_experiments)` - Plot multiple experiments

### Analysis
- `run_simulation_and_collect_data(width, height, num_experiments)` - Batch simulations
- `calculate_total_conductivity(clusters, ...)` - Compute total conductivity

## Physical Model

The simulation incorporates several physical phenomena:

1. **Electrical Resistance**: Base resistance calculated from stick dimensions
2. **Thermal Effects**: Joule heating modifies resistance based on:
   - Current flow
   - Material heat capacity
   - Temperature coefficient of resistance
3. **Quantum Tunneling**: Probability-based tunneling between sticks
4. **Thermal Expansion**: Temperature-dependent length changes

## Parameters

- **Stick Length**: Default 1.0 nm (nanometer scale)
- **Resistance per nm**: 1e-14 Ohms
- **Default Current**: 1e-5 A
- **Material Properties**: Configurable heat capacity, thermal coefficients

## Output

The program generates:
- Visual plots of stick distributions and clusters
- Conductivity vs volume percentage graphs
- Resistance calculations for percolating clusters
- Statistical analysis across multiple experiments

## Dependencies

- `numpy` - Numerical computations
- `matplotlib` - Visualization and plotting
- `openpyxl` - Excel file support (for data export)

## Author

Wlado - 2025-02-22

## License

This project is open source. Please refer to the license file for details.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.
