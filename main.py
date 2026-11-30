"""Run the complete checkout queue study."""

import os

from analytical import calculate_analytical_metrics
from analysis import (
    compare_results,
    compare_disciplines,
    create_cost_table,
    plot_arrival_sensitivity,
    plot_cost_and_waiting,
    plot_discipline_comparison,
    plot_distributions_and_test,
    plot_waiting_time,
    plot_warm_up,
    run_experiments,
    save_table,
)
from config import (
    BASELINE_QUEUE_DISCIPLINE,
    CUSTOMERS_PER_REPLICATION,
    RANDOM_SEED,
    WARM_UP_PROPORTION,
)
from simulation import run_simulation


def main():
    os.makedirs("figures", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    print("Analytical results:")
    print(calculate_analytical_metrics())

    print("\nRunning simulations...")
    simulation_results = run_experiments()

    print("\nComparing results...")
    comparison = compare_results(simulation_results[BASELINE_QUEUE_DISCIPLINE])
    for row in comparison:
        print(row)

    plot_waiting_time(comparison)

    print("\nComparing queue disciplines...")
    discipline_results = compare_disciplines(simulation_results)
    plot_discipline_comparison(discipline_results)

    print("\nCreating arrival-rate sensitivity graph...")
    plot_arrival_sensitivity()

    print("\nCreating operating-cost graph...")
    cost_results = create_cost_table()
    plot_cost_and_waiting(cost_results)

    warm_up = int(CUSTOMERS_PER_REPLICATION * WARM_UP_PROPORTION)
    print("\nCreating distribution and warm-up graphs...")
    detailed_results = run_simulation(
        discipline=BASELINE_QUEUE_DISCIPLINE,
        warm_up=warm_up,
        seed=RANDOM_SEED,
        collect_data=True,
    )
    goodness_of_fit = plot_distributions_and_test(detailed_results)
    plot_warm_up(detailed_results, warm_up)
    save_table(detailed_results["customer_data"], "customer_data.csv")

    print("\nGoodness-of-fit tests:")
    for row in goodness_of_fit:
        print(row)

    print("\nAll figures are in the figures folder.")
    print("All tables are in the results folder.")


if __name__ == "__main__":
    main()
