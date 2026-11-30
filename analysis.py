"""Create tables and figures for the checkout queue study."""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from analytical import calculate_analytical_metrics
from config import (
    ARRIVAL_RATE,
    CHECKOUT_COST_PER_HOUR,
    CONFIDENCE_LEVEL,
    CUSTOMERS_PER_REPLICATION,
    INITIAL_CHECKOUTS,
    MAXIMUM_MEAN_WAITING_TIME,
    NUMBER_OF_REPLICATIONS,
    QUEUE_DISCIPLINES,
    RANDOM_SEED,
    SERVICE_RATE,
    WARM_UP_PROPORTION,
)
from simulation import run_simulation


def save_table(data, filename):
    """Save a list of dictionaries as a CSV table."""
    os.makedirs("results", exist_ok=True)
    pd.DataFrame(data).to_csv("results/" + filename, index=False)


def run_experiments():
    """Run the configured replications for each queue discipline."""
    warm_up = int(CUSTOMERS_PER_REPLICATION * WARM_UP_PROPORTION)
    results = {}
    table = []

    for discipline_number, discipline in enumerate(QUEUE_DISCIPLINES):
        results[discipline] = []

        for replication in range(1, NUMBER_OF_REPLICATIONS + 1):
            seed = RANDOM_SEED + discipline_number * NUMBER_OF_REPLICATIONS + replication
            result = run_simulation(
                discipline=discipline,
                warm_up=warm_up,
                seed=seed,
            )
            result["replication"] = replication
            results[discipline].append(result)

            row = dict(result)
            row["discipline"] = discipline
            table.append(row)

        print("Finished", discipline, "simulations")

    save_table(table, "simulation_results.csv")
    return results


def confidence_interval(values):
    """Return the mean and Student's t confidence interval."""
    average = np.mean(values)
    standard_error = stats.sem(values)
    t_value = stats.t.ppf((1 + CONFIDENCE_LEVEL) / 2, len(values) - 1)
    margin = t_value * standard_error
    return average, average - margin, average + margin


def compare_results(simulation_results):
    """Compare FIFO simulation averages with analytical results."""
    theoretical = calculate_analytical_metrics()
    metrics = [
        ("mean_waiting_time", "mean_waiting_time"),
        ("mean_system_time", "mean_time_in_system"),
        ("mean_queue_length", "mean_queue_length"),
        ("mean_system_length", "mean_system_length"),
    ]
    rows = []

    for simulation_name, theoretical_name in metrics:
        values = [row[simulation_name] for row in simulation_results]
        simulated, lower, upper = confidence_interval(values)
        expected = theoretical[theoretical_name]

        rows.append(
            {
                "metric": simulation_name,
                "theoretical": expected,
                "simulated_mean": simulated,
                "confidence_lower": lower,
                "confidence_upper": upper,
                "relative_error": abs(simulated - expected) / expected,
            }
        )

    save_table(rows, "comparison.csv")
    return rows


def compare_disciplines(simulation_results):
    """Summarize FIFO, LIFO and SPT results with t confidence intervals."""
    rows = []

    for discipline, replications in simulation_results.items():
        values = [row["mean_waiting_time"] for row in replications]
        average, lower, upper = confidence_interval(values)
        rows.append(
            {
                "discipline": discipline,
                "mean_waiting_time": average,
                "confidence_lower": lower,
                "confidence_upper": upper,
            }
        )

    save_table(rows, "discipline_comparison.csv")
    return rows


def plot_waiting_time(comparison):
    """Plot theoretical and simulated performance measures."""
    labels = [row["metric"].replace("_", " ") for row in comparison]
    theoretical = [row["theoretical"] for row in comparison]
    simulated = [row["simulated_mean"] for row in comparison]
    positions = np.arange(len(labels))

    os.makedirs("figures", exist_ok=True)
    plt.bar(positions - 0.2, theoretical, width=0.4, label="Analytical")
    plt.bar(positions + 0.2, simulated, width=0.4, label="Simulation")
    plt.xticks(positions, labels, rotation=20)
    plt.ylabel("Value")
    plt.title("Analytical and simulated results")
    plt.legend()
    plt.tight_layout()
    plt.savefig("figures/theoretical_vs_simulated.png")
    plt.close()


def plot_arrival_sensitivity():
    """Plot analytical waiting time over a range of arrival rates."""
    os.makedirs("results", exist_ok=True)
    os.makedirs("figures", exist_ok=True)
    maximum_arrival_rate = INITIAL_CHECKOUTS * SERVICE_RATE * 0.99
    arrival_rates = np.linspace(0.05, maximum_arrival_rate, 100)
    rows = []

    for arrival_rate in arrival_rates:
        result = calculate_analytical_metrics(
            arrival_rate=arrival_rate,
            service_rate=SERVICE_RATE,
            checkouts=INITIAL_CHECKOUTS,
        )
        rows.append(
            {
                "arrival_rate": arrival_rate,
                "utilization": result["utilization"],
                "mean_waiting_time": result["mean_waiting_time"],
            }
        )

    pd.DataFrame(rows).to_csv("results/arrival_sensitivity.csv", index=False)
    plt.plot(arrival_rates, [row["mean_waiting_time"] for row in rows])
    plt.xlabel("Arrival rate (customers per minute)")
    plt.ylabel("Mean waiting time (minutes)")
    plt.title("Arrival-rate sensitivity")
    plt.tight_layout()
    plt.savefig("figures/arrival_rate_sensitivity.png")
    plt.close()


def plot_discipline_comparison(rows):
    """Plot average waiting time for each queue discipline."""
    os.makedirs("figures", exist_ok=True)
    data = pd.DataFrame(rows)
    errors = [
        data["mean_waiting_time"] - data["confidence_lower"],
        data["confidence_upper"] - data["mean_waiting_time"],
    ]

    plt.bar(data["discipline"], data["mean_waiting_time"], color="steelblue")
    plt.errorbar(
        data["discipline"],
        data["mean_waiting_time"],
        yerr=errors,
        fmt="none",
        color="black",
        capsize=4,
    )
    plt.ylabel("Mean waiting time (minutes)")
    plt.title("Queue discipline comparison")
    plt.tight_layout()
    plt.savefig("figures/queue_discipline_comparison.png")
    plt.close()


def create_cost_table():
    """Calculate checkout cost and theoretical waiting time for each option."""
    first_checkouts = int(ARRIVAL_RATE / SERVICE_RATE) + 1
    rows = []

    for checkouts in range(first_checkouts, 11):
        result = calculate_analytical_metrics(
            arrival_rate=ARRIVAL_RATE,
            service_rate=SERVICE_RATE,
            checkouts=checkouts,
        )
        rows.append(
            {
                "checkouts": checkouts,
                "operating_cost_per_hour": checkouts * CHECKOUT_COST_PER_HOUR,
                "mean_waiting_time": result["mean_waiting_time"],
                "meets_waiting_requirement": (
                    result["mean_waiting_time"] <= MAXIMUM_MEAN_WAITING_TIME
                ),
            }
        )

    save_table(rows, "operating_cost_and_waiting_time.csv")
    return rows


def plot_cost_and_waiting(rows):
    """Plot operating cost against theoretical waiting time."""
    os.makedirs("figures", exist_ok=True)
    data = pd.DataFrame(rows)
    plt.plot(
        data["mean_waiting_time"],
        data["operating_cost_per_hour"],
        marker="o",
    )
    plt.xlabel("Mean waiting time (minutes)")
    plt.ylabel("Operating cost (relative units per hour)")
    plt.title("Operating cost vs. waiting time")
    plt.tight_layout()
    plt.savefig("figures/operating_cost_vs_waiting_time.png")
    plt.close()


def plot_distributions_and_test(simulation_data):
    """Plot arrival/service samples and test them against exponential models."""
    os.makedirs("figures", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    service_times = simulation_data["service_times"]
    interarrival_times = simulation_data["interarrival_times"]
    rows = []

    samples = [
        ("interarrival_time", interarrival_times, ARRIVAL_RATE),
        ("service_time", service_times, SERVICE_RATE),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for axis, (name, values, rate) in zip(axes, samples):
        test = stats.kstest(values, "expon", args=(0, 1 / rate))
        rows.append(
            {
                "sample": name,
                "ks_statistic": test.statistic,
                "p_value": test.pvalue,
                "sample_size": len(values),
            }
        )

        axis.hist(values, bins=40, density=True, alpha=0.6, label="Simulation")
        x = np.linspace(0, np.percentile(values, 99), 200)
        axis.plot(x, stats.expon.pdf(x, scale=1 / rate), label="Expected")
        axis.set_title(name.replace("_", " "))
        axis.set_xlabel("Minutes")
        axis.set_ylabel("Density")
        axis.legend()

    fig.tight_layout()
    fig.savefig("figures/exponential_histograms.png")
    plt.close(fig)
    save_table(rows, "goodness_of_fit.csv")
    return rows


def plot_warm_up(simulation_data, warm_up):
    """Plot the moving average of waiting time and mark the warm-up end."""
    os.makedirs("figures", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    data = pd.DataFrame(simulation_data["customer_data"])
    data["moving_average"] = data["waiting_time"].rolling(
        window=1000, min_periods=1
    ).mean()
    data[["customer_number", "waiting_time", "moving_average"]].to_csv(
        "results/warm_up_moving_average.csv", index=False
    )

    plt.plot(data["customer_number"], data["moving_average"])
    plt.axvline(warm_up, color="red", linestyle="--", label="Warm-up end")
    plt.xlabel("Customer number")
    plt.ylabel("Moving average waiting time (minutes)")
    plt.title("Warm-up moving average")
    plt.legend()
    plt.tight_layout()
    plt.savefig("figures/warm_up_moving_average.png")
    plt.close()
