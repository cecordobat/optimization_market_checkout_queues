"""Run the complete checkout queue study."""

from analytical import calculate_analytical_metrics
from analysis import (
    compare_results,
    find_minimum_checkouts,
    plot_waiting_time,
    run_experiments,
)


def main():
    print("Analytical results:")
    print(calculate_analytical_metrics())

    print("\nRunning simulations...")
    simulation_results = run_experiments()

    print("\nComparing results...")
    comparison = compare_results(simulation_results)
    for row in comparison:
        print(row)

    plot_waiting_time(comparison)

    print("\nFinding the minimum number of checkouts...")
    checkouts, result = find_minimum_checkouts()
    print("Minimum checkouts:", checkouts)
    print("Result:", result)


if __name__ == "__main__":
    main()
