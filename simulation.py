"""Simple random simulation for the M/M/c checkout system."""

import random

import simpy

from config import (
    ARRIVAL_RATE,
    CUSTOMERS_PER_REPLICATION,
    INITIAL_CHECKOUTS,
    RANDOM_SEED,
    SERVICE_RATE,
)


def run_simulation(
    arrival_rate=ARRIVAL_RATE,
    service_rate=SERVICE_RATE,
    checkouts=INITIAL_CHECKOUTS,
    discipline="FIFO",
    customers=CUSTOMERS_PER_REPLICATION,
    warm_up=0,
    seed=RANDOM_SEED,
    collect_data=False,
):
    """Run one simulation and return its performance measures."""
    if discipline not in ("FIFO", "LIFO", "SPT"):
        raise ValueError("discipline must be FIFO, LIFO or SPT")

    env = simpy.Environment()
    checkout = simpy.PriorityResource(env, capacity=checkouts)
    random_generator = random.Random(seed)

    waiting_times = []
    system_times = []
    service_times = []
    interarrival_times = []
    customer_data = []
    busy_time = 0

    def customer(number, interarrival_time):
        nonlocal busy_time

        arrival_time = env.now
        service_time = random_generator.expovariate(service_rate)

        if discipline == "FIFO":
            priority = (number, number)
        elif discipline == "LIFO":
            priority = (-number, number)
        else:
            priority = (service_time, number)

        with checkout.request(priority=priority) as request:
            yield request
            waiting_time = env.now - arrival_time
            yield env.timeout(service_time)

        busy_time += service_time
        system_time = waiting_time + service_time

        if number > warm_up:
            waiting_times.append(waiting_time)
            system_times.append(system_time)
            service_times.append(service_time)
            interarrival_times.append(interarrival_time)

        if collect_data:
            customer_data.append(
                {
                    "customer_number": number,
                    "interarrival_time": interarrival_time,
                    "service_time": service_time,
                    "waiting_time": waiting_time,
                    "system_time": system_time,
                }
            )

    def arrivals():
        for number in range(1, customers + 1):
            interarrival_time = random_generator.expovariate(arrival_rate)
            yield env.timeout(interarrival_time)
            env.process(customer(number, interarrival_time))

    env.process(arrivals())
    env.run()

    if not waiting_times:
        raise ValueError("No customers remain after the warm-up period")

    mean_waiting_time = sum(waiting_times) / len(waiting_times)
    mean_system_time = sum(system_times) / len(system_times)

    results = {
        "mean_waiting_time": mean_waiting_time,
        "mean_system_time": mean_system_time,
        "mean_queue_length": arrival_rate * mean_waiting_time,
        "mean_system_length": arrival_rate * mean_system_time,
        "utilization": busy_time / (checkouts * env.now),
    }

    if collect_data:
        results["customer_data"] = customer_data
        results["service_times"] = service_times
        results["interarrival_times"] = interarrival_times

    return results
