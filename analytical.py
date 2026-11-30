"""Theoretical M/M/c queue calculations."""

import math
from typing import Any

from config import ARRIVAL_RATE, INITIAL_CHECKOUTS, SERVICE_RATE


def calculate_analytical_metrics(
    arrival_rate: float = ARRIVAL_RATE,
    service_rate: float = SERVICE_RATE,
    checkouts: int = INITIAL_CHECKOUTS,
) -> dict[str, Any]:
    """Calculate the standard steady-state indicators for an M/M/c queue.

    The system is stable only when the overall utilization is less than one.
    """
    if arrival_rate <= 0:
        raise ValueError("arrival_rate must be greater than zero")
    if service_rate <= 0:
        raise ValueError("service_rate must be greater than zero")
    if isinstance(checkouts, bool) or not isinstance(checkouts, int) or checkouts <= 0:
        raise ValueError("checkouts must be a positive integer")

    offered_load = arrival_rate / service_rate
    utilization = arrival_rate / (checkouts * service_rate)
    stable = utilization < 1

    if not stable:
        saturation_point = checkouts * service_rate
        return {
            "offered_load": offered_load,
            "utilization": utilization,
            "stable": False,
            "probability_empty": None,
            "probability_waiting": None,
            "mean_waiting_time": None,
            "mean_time_in_system": None,
            "mean_queue_length": None,
            "mean_system_length": None,
            "saturation_point": saturation_point,
        }

    finite_sum = sum(
        offered_load**n / math.factorial(n)
        for n in range(checkouts)
    )
    tail_term = (
        offered_load**checkouts
        / (math.factorial(checkouts) * (1 - utilization))
    )
    probability_empty = 1 / (finite_sum + tail_term)
    probability_waiting = tail_term * probability_empty
    mean_waiting_time = probability_waiting / (
        checkouts * service_rate - arrival_rate
    )
    mean_time_in_system = mean_waiting_time + 1 / service_rate
    mean_queue_length = arrival_rate * mean_waiting_time
    mean_system_length = arrival_rate * mean_time_in_system
    saturation_point = checkouts * service_rate

    return {
        "offered_load": offered_load,
        "utilization": utilization,
        "stable": stable,
        "probability_empty": probability_empty,
        "probability_waiting": probability_waiting,
        "mean_waiting_time": mean_waiting_time,
        "mean_time_in_system": mean_time_in_system,
        "mean_queue_length": mean_queue_length,
        "mean_system_length": mean_system_length,
        "saturation_point": saturation_point,
    }


def calculate_mm_c(
    arrival_rate: float = ARRIVAL_RATE,
    service_rate: float = SERVICE_RATE,
    checkouts: int = INITIAL_CHECKOUTS,
) -> dict[str, Any]:
    """Alias for the analytical M/M/c calculation."""
    return calculate_analytical_metrics(arrival_rate, service_rate, checkouts)


if __name__ == "__main__":
    results = calculate_analytical_metrics()
    print(f"Offered load: {results['offered_load']:.4f}")
    print(f"Utilization: {results['utilization']:.2%}")
    print(f"Stable: {results['stable']}")
    print(f"Probability of an empty system: {results['probability_empty']:.2%}")
    print(f"Probability of waiting: {results['probability_waiting']:.2%}")
    print(f"Mean waiting time: {results['mean_waiting_time']:.4f} min")
    print(f"Mean time in the system: {results['mean_time_in_system']:.4f} min")
    print(f"Mean queue length: {results['mean_queue_length']:.4f}")
    print(f"Mean system length: {results['mean_system_length']:.4f}")
    print(f"Saturation point: {results['saturation_point']:.4f} customers/min")

