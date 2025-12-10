import flwr as fl
import numpy as np
from typing import Dict, List, Tuple, Optional

# Define the server strategy
class SaveModelStrategy(fl.server.strategy.FedAvg):
    def aggregate_fit(
        self,
        rnd: int,
        results: List[Tuple[fl.server.client_proxy.ClientProxy, fl.common.FitRes]],
        failures: List[BaseException],
    ) -> Optional[fl.common.Weights]:
        # Call aggregate_fit from base class (FedAvg) to aggregate parameters and metrics
        aggregated_weights = super().aggregate_fit(rnd, results, failures)
        if aggregated_weights is not None:
            # Save aggregated_weights
            print(f"Saving round {rnd} aggregated_weights...")
            np.savez(f"round-{rnd}-weights.npz", *aggregated_weights)
        return aggregated_weights

# Define strategy
strategy = SaveModelStrategy(
    min_fit_clients=2,  # Minimum number of clients to be sampled for the next round
    min_available_clients=2,  # Minimum number of clients that need to be connected to the server before a training round can start
    min_eval_clients=2,  # Minimum number of clients to be sampled for evaluation
)

# Start Flower server
fl.server.start_server(
    server_address="0.0.0.0:8080",
    config={"num_rounds": 3},  # Run for 3 rounds
    strategy=strategy,
)
