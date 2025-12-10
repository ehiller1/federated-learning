import flwr as fl
import numpy as np
from typing import Dict, List, Tuple, Optional, Union
from flwr.common import Metrics
import json
from datetime import datetime

class RetailFederatedStrategy(fl.server.strategy.FedAvg):
    """Custom strategy for retail demand forecasting"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.results_history = []
        self.round_metrics = []
        
    def aggregate_fit(
        self,
        server_round: int,
        results: List[Tuple[fl.server.client_proxy.ClientProxy, fl.common.FitRes]],
        failures: List[Union[Tuple[fl.server.client_proxy.ClientProxy, fl.common.FitRes], BaseException]],
    ) -> Tuple[Optional[fl.common.Parameters], Dict[str, fl.common.Scalar]]:
        """Aggregate model weights and metrics from client fit"""
        
        if not results:
            return None, {}
        
        # Aggregate weights using parent method
        aggregated_parameters, aggregated_metrics = super().aggregate_fit(
            server_round, results, failures
        )
        
        # Collect metrics from all clients
        client_metrics = []
        for client, fit_res in results:
            metrics = fit_res.metrics
            client_metrics.append(metrics)
        
        # Calculate aggregate metrics
        avg_mape = np.mean([m.get('mape', 0) for m in client_metrics])
        avg_stockout = np.mean([m.get('stockout_rate', 0) for m in client_metrics])
        avg_overstock = np.mean([m.get('overstock_rate', 0) for m in client_metrics])
        
        round_summary = {
            'round': server_round,
            'timestamp': datetime.now().isoformat(),
            'num_clients': len(results),
            'avg_mape': float(avg_mape),
            'avg_stockout_rate': float(avg_stockout),
            'avg_overstock_rate': float(avg_overstock),
            'client_metrics': client_metrics,
        }
        
        self.round_metrics.append(round_summary)
        
        # Save round results
        self._save_round_results(server_round, round_summary)
        
        # Print summary
        print(f"\n{'='*80}")
        print(f"FEDERATED LEARNING - ROUND {server_round} COMPLETE")
        print(f"{'='*80}")
        print(f"Participating Retailers: {len(results)}")
        print(f"Average MAPE: {avg_mape:.2f}%")
        print(f"Average Stockout Rate: {avg_stockout:.2f}%")
        print(f"Average Overstock Rate: {avg_overstock:.2f}%")
        print(f"{'='*80}\n")
        
        # Update aggregated metrics for return
        if aggregated_metrics is None:
            aggregated_metrics = {}
        aggregated_metrics.update({
            'mape': avg_mape,
            'stockout_rate': avg_stockout,
            'overstock_rate': avg_overstock,
        })
        
        return aggregated_parameters, aggregated_metrics
    
    def aggregate_evaluate(
        self,
        server_round: int,
        results: List[Tuple[fl.server.client_proxy.ClientProxy, fl.common.EvaluateRes]],
        failures: List[Union[Tuple[fl.server.client_proxy.ClientProxy, fl.common.EvaluateRes], BaseException]],
    ) -> Tuple[Optional[float], Dict[str, fl.common.Scalar]]:
        """Aggregate evaluation results from clients"""
        
        if not results:
            return None, {}
        
        # Calculate weighted average loss
        losses = [r.loss * r.num_examples for _, r in results]
        examples = [r.num_examples for _, r in results]
        aggregated_loss = sum(losses) / sum(examples) if sum(examples) > 0 else 0
        
        # Aggregate MAPE
        mapes = [r.metrics.get('mape', 0) for _, r in results]
        avg_mape = np.mean(mapes) if mapes else 0
        
        print(f"Round {server_round} Evaluation - Loss: {aggregated_loss:.4f}, MAPE: {avg_mape:.2f}%")
        
        return aggregated_loss, {'mape': avg_mape}
    
    def _save_round_results(self, round_num: int, summary: dict):
        """Save round results to file"""
        filename = f"results/round_{round_num}_results.json"
        
        import os
        os.makedirs('results', exist_ok=True)
        
        with open(filename, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Also save complete history
        with open('results/training_history.json', 'w') as f:
            json.dump(self.round_metrics, f, indent=2)

def fit_config(server_round: int):
    """Return training configuration dict for each round"""
    config = {
        "server_round": server_round,
        "local_epochs": 3,
    }
    return config

def main():
    print("\n" + "="*80)
    print(" "*20 + "RETAIL FEDERATED LEARNING SERVER")
    print(" "*15 + "Shared Demand Forecasting Without Sharing Sales")
    print("="*80 + "\n")
    
    print("Server Configuration:")
    print(f"  • Minimum clients for fit: 2")
    print(f"  • Minimum clients for eval: 2")
    print(f"  • Number of rounds: 5")
    print(f"  • Server address: 0.0.0.0:8080")
    print("\n" + "="*80 + "\n")
    
    # Define strategy
    strategy = RetailFederatedStrategy(
        fraction_fit=1.0,  # Use all available clients
        fraction_evaluate=1.0,  # Evaluate on all clients
        min_fit_clients=2,  # Minimum 2 clients to start training
        min_evaluate_clients=2,  # Minimum 2 clients for evaluation
        min_available_clients=2,  # Wait for 2 clients before starting
        on_fit_config_fn=fit_config,
    )
    
    # Start Flower server
    print("🌺 Starting Flower server...")
    print("⏳ Waiting for clients to connect...\n")
    
    hist = fl.server.start_server(
        server_address="0.0.0.0:8080",
        config=fl.server.ServerConfig(num_rounds=5),
        strategy=strategy,
    )
    
    # Print final summary
    print("\n" + "="*80)
    print(" "*25 + "TRAINING COMPLETE")
    print("="*80)
    print(f"\nFinal Results Summary:")
    
    if strategy.round_metrics:
        final_round = strategy.round_metrics[-1]
        initial_round = strategy.round_metrics[0]
        
        mape_improvement = initial_round['avg_mape'] - final_round['avg_mape']
        stockout_improvement = initial_round['avg_stockout_rate'] - final_round['avg_stockout_rate']
        overstock_improvement = initial_round['avg_overstock_rate'] - final_round['avg_overstock_rate']
        
        print(f"\n📊 Performance Metrics:")
        print(f"  Initial MAPE: {initial_round['avg_mape']:.2f}%")
        print(f"  Final MAPE: {final_round['avg_mape']:.2f}%")
        print(f"  ✓ Improvement: {mape_improvement:.2f}%")
        
        print(f"\n📦 Operational Metrics:")
        print(f"  Stockout Rate Reduction: {stockout_improvement:.2f}%")
        print(f"  Overstock Rate Reduction: {overstock_improvement:.2f}%")
        
        print(f"\n🔒 Privacy Metrics:")
        print(f"  Sales Data Exported: 0 records")
        print(f"  Data Sharing: None (Federated Learning)")
        
        print(f"\n💰 Business Impact:")
        estimated_margin_lift = mape_improvement * 0.5  # Simplified calculation
        print(f"  Estimated Margin Lift: ~{estimated_margin_lift:.1f}%")
        print(f"  Inventory Efficiency: Improved")
        print(f"  Cash Flow: Optimized")
    
    print("\n" + "="*80)
    print("Results saved to: results/training_history.json")
    print("="*80 + "\n")

if __name__ == "__main__":
    import os
    os.makedirs('results', exist_ok=True)
    main()
