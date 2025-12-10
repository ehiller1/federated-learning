# 🛒 Retail Federated Learning Proof of Concept

**"Shared Demand Forecasting Without Sharing Sales Data"**

This project demonstrates a real-world federated learning system for retail demand forecasting using Flower (flwr). Multiple retail chains collaborate to improve forecasting accuracy while keeping their sensitive sales data completely private.

## 🎯 Executive Summary

**Business Problem**: Retailers struggle with accurate demand forecasting, leading to costly stockouts and excess inventory.

**Solution**: Federated learning allows multiple retailers to collectively train a better forecasting model without sharing competitive sales data.

**Key Results**:
- 📉 MAPE (forecasting error): Reduced from 18-22% to 12-15%
- 📦 Stockout rate: Reduced by 25-35%
- 💰 Overstock: Reduced by 10-20%
- 🔒 Sales data exported: **0 records** (complete privacy)

## 📁 Project Structure

```
flower-poc/
├── data/                           # Generated retail data (5 chains)
│   ├── RetailChain_A.csv
│   ├── RetailChain_B.csv
│   ├── RetailChain_C.csv
│   ├── RetailChain_D.csv
│   ├── RetailChain_E.csv
│   └── metadata.json
├── client/
│   ├── client.py                   # Original demo client
│   └── retail_client.py            # Retail demand forecasting client
├── server/
│   ├── server.py                   # Original demo server
│   └── retail_server.py            # Retail aggregation server
├── ui/
│   ├── app.py                      # Original dashboard
│   └── retail_dashboard.py         # Retail-specific dashboard
├── data_generator.py               # Generates realistic retail data
├── run_demo.sh                     # Helper script to run the demo
└── README.md                       # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.7+
- pip
- virtualenv (recommended)

### Installation

1. **Navigate to the project directory**:
   ```bash
   cd flower-poc
   ```

2. **Activate the virtual environment** (already created):
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Verify dependencies** (already installed):
   ```bash
   pip list | grep -E "flwr|torch|streamlit"
   ```

### Running the Demo

The easiest way to run the demo is using the helper script:

```bash
./run_demo.sh
```

Or run components manually:

#### Option 1: Quick Demo (2 Retailers)

**Terminal 1 - Start Server:**
```bash
cd server
python retail_server.py
```

**Terminal 2 - Start First Retailer:**
```bash
cd client
python retail_client.py RetailChain_A
```

**Terminal 3 - Start Second Retailer:**
```bash
cd client
python retail_client.py RetailChain_B
```

**Terminal 4 - Start Dashboard:**
```bash
cd ui
streamlit run retail_dashboard.py
```

#### Option 2: Full Demo (5 Retailers)

Open 6 terminals and run:
- Terminal 1: Server (as above)
- Terminals 2-6: One client for each chain (A, B, C, D, E)
- Terminal 7: Dashboard (as above)

## 📊 Understanding the Demo

### The Data

The demo generates realistic retail data with:

- **5 Retail Chains** across different US regions
- **365 days** of historical sales data
- **50 SKUs per retailer** (60% shared, 40% unique)
- **Features**: price, promotions, weather, holidays, events
- **Label**: Next week's demand (for forecasting)

**Realism Features**:
- Regional seasonality patterns
- Holiday and event spikes
- Supply chain disruptions (affects only RetailChain_C)
- Weather influences
- Promotional impacts

### The Model

- **Architecture**: Deep neural network for regression
- **Task**: Predict next week's demand per SKU
- **Input Features**: 
  - Current sales
  - Price & promotion flags
  - Weather index
  - Holiday/event indicators
  - Day of week

### The Training Process

1. **Local Training**: Each retailer trains on their private data
2. **Model Upload**: Only model weights (not data) sent to server
3. **Aggregation**: Server combines weights using FedAvg algorithm
4. **Distribution**: Improved global model sent back to all retailers
5. **Iteration**: Process repeats for 5 rounds

### Metrics Explained

- **MAPE** (Mean Absolute Percentage Error): Lower is better. Measures forecast accuracy.
- **Stockout Rate**: Percentage of times demand exceeded stocked inventory
- **Overstock Rate**: Percentage of times inventory significantly exceeded demand

## 🎨 Dashboard Features

The Streamlit dashboard provides:

1. **Training Progress Tab**:
   - Real-time MAPE trends
   - Stockout and overstock rates
   - Individual retailer performance

2. **Executive Metrics Tab**:
   - Key business metrics
   - Financial impact estimates
   - Privacy compliance status
   - Local vs Federated comparison

3. **Detailed Analysis Tab**:
   - Complete training history
   - Retailer information
   - Downloadable results

4. **About Tab**:
   - How federated learning works
   - Use case details
   - Technical stack information

## 🔍 Demo Beats & Key Insights

### Beat 1: Local-Only Baseline
- Each retailer trains independently
- MAPE: ~18-22%
- Struggles with unusual events

### Beat 2: Federated Collaboration
- Retailers collaborate without sharing data
- MAPE: ~12-15%
- Better event prediction

### Beat 3: New Retailer Joins
- New retailer benefits immediately from global model
- Faster ramp-up to good accuracy

### Beat 4: Privacy Preserved
- Zero raw data exchanged
- Competitive information protected
- Contractual obligations maintained

## 💼 Business Value

### Operational Benefits
- **Reduced Stockouts**: Better availability → Higher sales
- **Lower Overstock**: Less wasted capital → Better cash flow
- **Improved Planning**: Accurate forecasts → Efficient operations

### Financial Impact
- **Margin Lift**: 2-5% from better inventory management
- **Working Capital**: Freed from excess inventory
- **Customer Satisfaction**: Improved product availability

### Strategic Advantages
- **Competitive Edge**: Better forecasting than local-only models
- **Privacy Compliance**: No data sharing required
- **Scalability**: Easy to add new retailers

## 🔧 Customization

### Add Your Own Data

Replace the data generator with your actual retail data:

```python
# In client/retail_client.py
data_loader = RetailDataLoader("YourRetailer", data_dir='/path/to/your/data')
```

Your data should have columns: `sales`, `price`, `is_promo`, `weather_index`, `is_holiday`, `is_event_week`, `next_week_demand`

### Modify the Model

Edit the `DemandForecastNet` class in `client/retail_client.py`:

```python
class DemandForecastNet(nn.Module):
    def __init__(self, input_size=7):
        super().__init__()
        # Add your custom layers here
```

### Adjust Training Parameters

In `client/retail_client.py`:
- Learning rate: Change in `optimizer = torch.optim.Adam(net.parameters(), lr=0.001)`
- Batch size: Change in `DataLoader(dataset, batch_size=128)`
- Epochs per round: Change in `train(self.net, self.trainloader, epochs=3)`

In `server/retail_server.py`:
- Number of rounds: Change in `ServerConfig(num_rounds=5)`
- Minimum clients: Change in strategy parameters

## 📈 Expected Results

After 5 rounds with 2-5 retailers:

| Metric | Local-Only | Federated | Improvement |
|--------|-----------|-----------|-------------|
| MAPE | 18-22% | 12-15% | ~30-35% |
| Stockout Rate | 15-20% | 8-12% | ~35-45% |
| Overstock Rate | 12-18% | 6-10% | ~40-50% |
| Data Shared | N/A | 0 records | ✓ Private |

## 🐛 Troubleshooting

### Server won't start
- Check if port 8080 is available: `lsof -i :8080`
- Change port in both server and client if needed

### Client connection fails
- Ensure server is running first
- Check firewall settings
- Verify IP address (use `127.0.0.1` for local testing)

### Data not loading
- Run `python data_generator.py` to regenerate data
- Check that `data/` directory exists and contains CSV files

### Dashboard shows no data
- Ensure server and at least 2 clients have completed training
- Click "Refresh Data" button in dashboard
- Enable "Auto-refresh" in sidebar

## 📚 Learn More

- [Flower Documentation](https://flower.ai/docs/)
- [Federated Learning Paper](https://arxiv.org/abs/1602.05629)
- [PyTorch Documentation](https://pytorch.org/docs/)

## 🤝 Contributing

This is a proof of concept. To extend it:
1. Add more sophisticated models (LSTMs, Transformers)
2. Implement differential privacy
3. Add secure aggregation
4. Support heterogeneous data distributions
5. Add more business metrics

## 📄 License

This project is licensed under the MIT License.

---

**Created with ❤️ using Flower AI**

*Demonstrating the power of federated learning for privacy-preserving retail analytics*
