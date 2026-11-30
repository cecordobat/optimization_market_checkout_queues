"""Compare simulation results, calculate statistics, and optimize checkouts."""

import csv
import os

import matplotlib.pyplot as plt

from analytical import calculate_analytical_metrics
from config import (
    ARRIVAL_RATE,
    BASELINE_QUEUE_DISCIPLINE,
    CONFIDENCE_LEVEL,
    CUSTOMERS_PER_REPLICATION,
    INITIAL_CHECKOUTS,
    MAXIMUM_MEAN_WAITING_TIME,
    NUMBER_OF_REPLICATIONS,
    RANDOM_SEED,
    SERVICE_RATE,
    WARM_UP_PROPORTION,
)
from simulation import run_simulation


def run_experiments():
    """Run 30 independent replications and save one row per replication."""
    warm_up = int(CUSTOMERS_PER_REPLICATION * WARM_UP_PROPORTION)
    results = []

    for replication in range(1, NUMBER_OF_REPLICATIONS + 1):
        result = run_simulation(
            warm_up=warm_up,
            discipline=BASELINE_QUEUE_DISCIPLINE,
            seed=RANDOM_SEED + replication,
        )
        result["replication"] = replication
        results.append(result)

        print(
            "Replication",
            replication,
            "mean waiting:",
            round(result["mean_waiting_time"], 4),
        )

    os.makedirs("results", exist_ok=True)
    with open("results/simulation_results.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    return results


def mean(values):
    return sum(values) / len(values)


def confidence_interval(values):
    """Use a simple 95% confidence interval for 30 replications."""
    sample_mean = mean(values)
    variance = sum((value - sample_mean) ** 2 for value in values) / (
        len(values) - 1
    )
    standard_error = variance ** 0.5 / len(values) ** 0.5
    margin = 2 * standard_error
    return sample_mean, sample_mean - margin, sample_mean + margin


def compare_results(simulation_results):
    """Compare analytical and simulation means."""
    theoretical = calculate_analytical_metrics()
    metrics = [
        ("mean_waiting_time", "Mean waiting time"),
        ("mean_system_time", "Mean system time"),
        ("mean_queue_length", "Mean queue length"),
        ("mean_system_length", "Mean system length"),
    ]

    comparison = []
    for key, name in metrics:
        values = [row[key] for row in simulation_results]
        simulated, lower, upper = confidence_interval(values)

        if key in ("mean_waiting_time",):
            theoretical_value = theoretical["mean_waiting_time"]
        elif key == "mean_system_time":
            theoretical_value = theoretical["mean_time_in_system"]
        elif key == "mean_queue_length":
            theoretical_value = theoretical["mean_queue_length"]
        else:
            theoretical_value = theoretical["mean_system_length"]

        relative_error = abs(simulated - theoretical_value) / theoretical_value
        comparison.append(
            {
                "metric": name,
                "theoretical": theoretical_value,
                "simulated": simulated,
                "lower": lower,
                "upper": upper,
                "relative_error": relative_error,
            }
        )

    os.makedirs("results", exist_ok=True)
    with open("results/comparison.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=comparison[0].keys())
        writer.writeheader()
        writer.writerows(comparison)

    return comparison


def find_minimum_checkouts():
    """Try one more checkout at a time until waiting meets the requirement."""
    warm_up = int(CUSTOMERS_PER_REPLICATION * WARM_UP_PROPORTION)

    for checkouts in range(1, 11):
        result = run_simulation(
            checkouts=checkouts,
            warm_up=warm_up,
            discipline=BASELINE_QUEUE_DISCIPLINE,
        )
        waiting_time = result["mean_waiting_time"]
        print("Checkouts:", checkouts, "waiting:", round(waiting_time, 4))

        if waiting_time is not None and waiting_time <= MAXIMUM_MEAN_WAITING_TIME:
            return checkouts, result

    return None, None


def plot_waiting_time(comparison):
    """Create one simple bar chart comparing waiting-time estimates."""
    os.makedirs("figures", exist_ok=True)

    labels = [comparison[0]["metric"]]
    values = [comparison[0]["theoretical"], comparison[0]["simulated"]]
    colors = ["orange", "blue"]

    plt.bar(["Analytical", "Simulation"], values, color=colors)
    plt.ylabel("Minutes")
    plt.title("Mean waiting time")
    plt.savefig("figures/waiting_time_comparison.png")
    plt.close()
