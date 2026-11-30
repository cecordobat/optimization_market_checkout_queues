# Simulation and Optimization of Supermarket Checkout Queues

An academic project scaffold for studying supermarket checkout queues with
discrete-event simulation and an analytical M/M/c model. The project will
compare FIFO, LIFO, and SPT queue disciplines and determine the minimum number
of checkouts that meets a mean waiting-time constraint.

## Variant 1 configuration

- Arrival rate: 0.8 customers per minute
- Service rate: 0.5 customers per minute per checkout
- Initial checkouts: 2
- Queue capacity: unlimited
- Customers per replication: 100,000
- Independent replications: 30
- Preliminary warm-up: 20% of each replication
- Confidence level: 95%
- Maximum mean waiting time: 1 minute
- Interarrival and service times: exponential

## Requirements and execution

Use Python 3.10 or later. Install the dependencies with:

```text
python -m pip install -r requirements.txt
```

Run the full experiment and create its figures and tables with:

```text
python main.py
```

The run can take several minutes because it performs the configured number of
replications for each queue discipline.

## Generated files

The program saves figures in `figures/` and CSV tables in `results/`.
The figures include arrival-rate sensitivity, queue-discipline comparison,
operating cost versus waiting time, exponential histograms, warm-up moving
average, and theoretical versus simulated results.

The CSV files include replication results, comparison tables, confidence
intervals, goodness-of-fit tests, customer data, and the cost/waiting-time
scenarios. Confidence intervals use Student's t distribution.

No real operating cost was supplied, so the cost graph uses an illustrative
relative index of 1 cost unit per checkout-hour. Change
`CHECKOUT_COST_PER_HOUR` in `config.py` to use a real value.

## Project layout

- `config.py`: model parameters and experiment settings
- `analytical.py`: theoretical M/M/c calculations
- `simulation.py`: SimPy discrete-event simulation
- `analysis.py`: statistical comparison, optimization, and visualizations
- `main.py`: application entry point
- `data/`: generated simulation datasets
- `figures/`: generated charts and diagrams
- `results/`: aggregated simulation and statistical results
