"""Simple random simulation for the M/M/c checkout system."""

import random

import simpy

from config import (
    ARRIVAL_RATE,
    CUSTOMERS_PER_REPLICATION,
    INITIAL_CHECKOUTS,
    RANDOM_SEED,
    SERVICE_RATE,
    WARM_UP_PROPORTION,
)


def run_simulation(
    arrival_rate=ARRIVAL_RATE,
    service_rate=SERVICE_RATE,
    checkouts=INITIAL_CHECKOUTS,
    discipline="FIFO",
    customers=CUSTOMERS_PER_REPLICATION,
    warm_up=0,
    seed=RANDOM_SEED,
):
    """Run one replication and return the basic simulation results."""
    env = simpy.Environment()
    checkout = simpy.Resource(env, capacity=checkouts)
    rng = random.Random(seed)

    waiting_times = []
    system_times = []
    arrival_count = 0
    busy_time = 0

    def customer():
        nonlocal arrival_count
        nonlocal busy_time

        arrival_count += 1
        arrival_time = env.now
        service_time = rng.expovariate(service_rate)

        request = checkout.request()
        request.arrival_number = arrival_count
        request.service_time = service_time

        if discipline == "LIFO" and request in checkout.queue:
            checkout.queue.sort(
                key=lambda item: getattr(item, "arrival_number", 0),
                reverse=True,
            )
        elif discipline == "SPT" and request in checkout.queue:
            checkout.queue.sort(
                key=lambda item: getattr(item, "service_time", float("inf"))
            )

        yield request

        waiting_time = env.now - arrival_time
        yield env.timeout(service_time)
        busy_time += service_time
        checkout.release(request)

        if arrival_count > warm_up:
            waiting_times.append(waiting_time)
            system_times.append(waiting_time + service_time)

    def arrivals():
        while arrival_count < customers:
            yield env.timeout(rng.expovariate(arrival_rate))
            env.process(customer())

    env.process(arrivals())
    env.run()

    if len(waiting_times) == 0:
        return {
            "mean_waiting_time": None,
            "mean_system_time": None,
            "mean_queue_length": None,
            "mean_system_length": None,
            "utilization": None,
        }

    mean_waiting = sum(waiting_times) / len(waiting_times)
    mean_system = sum(system_times) / len(system_times)

    return {
        "mean_waiting_time": mean_waiting,
        "mean_system_time": mean_system,
        "mean_queue_length": arrival_rate * mean_waiting,
        "mean_system_length": arrival_rate * mean_system,
        "utilization": busy_time / (checkouts * env.now),
    }
