# 🚀 Quick Start Guide - Retail Federated Learning

## TL;DR - Run the Demo in 5 Minutes

### Step 1: Open 4 Terminals

### Step 2: Start Components

**Terminal 1 - Server:**
```bash
cd /Users/erichillerbrand/CascadeProjects/windsurf-project-4/flower-poc
source venv/bin/activate
cd server
python retail_server.py
```

**Terminal 2 - First Retailer:**
```bash
cd /Users/erichillerbrand/CascadeProjects/windsurf-project-4/flower-poc
source venv/bin/activate
cd client
python retail_client.py RetailChain_A
```

**Terminal 3 - Second Retailer:**
```bash
cd /Users/erichillerbrand/CascadeProjects/windsurf-project-4/flower-poc
source venv/bin/activate
cd client
python retail_client.py RetailChain_B
```

**Terminal 4 - Dashboard:**
```bash
cd /Users/erichillerbrand/CascadeProjects/windsurf-project-4/flower-poc
source venv/bin/activate
cd ui
streamlit run retail_dashboard.py
```

### Step 3: Watch the Magic! ✨

1. The dashboard will open in your browser (typically http://localhost:8501)
2. Watch as 2 retailers train together without sharing data
3. See MAPE improve from ~20% to ~13-15%
4. Observe stockout and overstock rates decrease

### Step 4: Add More Retailers (Optional)

Open additional terminals and run:
```bash
cd client
python retail_client.py RetailChain_C  # Terminal 5
python retail_client.py RetailChain_D  # Terminal 6
python retail_client.py RetailChain_E  # Terminal 7
```

## What You're Seeing

### The Server
- Coordinates the federated learning
- Aggregates model updates from retailers
- Never sees raw sales data

### The Clients (Retailers)
- Train on their private data
- Send only model updates to server
- Receive improved global model back

### The Dashboard
- Real-time monitoring
- Business metrics (MAPE, stockouts, overstock)
- Privacy compliance tracking

## Expected Timeline

- **Round 1** (30-60 seconds): Initial training, MAPE ~18-20%
- **Round 2** (30-60 seconds): Learning patterns, MAPE ~16-18%
- **Round 3** (30-60 seconds): Improving, MAPE ~14-16%
- **Round 4** (30-60 seconds): Convergence, MAPE ~13-15%
- **Round 5** (30-60 seconds): Final model, MAPE ~12-14%

**Total time: ~3-5 minutes**

## Key Metrics to Watch

### MAPE (Mean Absolute Percentage Error)
- **Baseline (Local)**: 18-22%
- **Federated**: 12-15%
- **Lower is better** - measures forecast accuracy

### Stockout Rate
- **Baseline**: 15-20%
- **Federated**: 8-12%
- Percentage of times demand exceeded inventory

### Overstock Rate
- **Baseline**: 12-18%
- **Federated**: 6-10%
- Percentage of times inventory exceeded demand significantly

### Sales Data Exported
- **Always**: 0 records
- Complete privacy preserved

## Troubleshooting

### "Address already in use" error
```bash
# Kill process on port 8080
lsof -i :8080
kill -9 <PID>
```

### "Data file not found" error
```bash
# Regenerate data
python data_generator.py
```

### Dashboard shows no data
- Wait for at least 1 training round to complete
- Click "Refresh Data" button
- Ensure server and clients are running

### Client can't connect to server
- Ensure server started first
- Check server terminal for "Starting Flower server" message
- Verify no firewall blocking port 8080

## Demo Script for Presentations

1. **Setup** (1 min): Show the 4 terminals starting
2. **Context** (1 min): Explain the retail problem
3. **Watch Training** (3 min): Show metrics improving in dashboard
4. **Highlight Privacy** (1 min): Point out "Sales Data Exported: 0"
5. **Show Impact** (1 min): Executive metrics tab - business value
6. **Q&A** (remaining time)

## Next Steps

After running the demo:
1. Explore the dashboard tabs
2. Review the code in `client/retail_client.py`
3. Check the results in `server/results/training_history.json`
4. Try adding your own retail data
5. Customize the model architecture

## Common Questions

**Q: Is this real federated learning?**
A: Yes! The retailers never share raw data, only model parameters.

**Q: How does it compare to centralized learning?**
A: Similar accuracy, but with complete privacy preservation.

**Q: Can I use my own data?**
A: Yes! Replace the generated data with your CSV files.

**Q: What if retailers have very different data?**
A: Federated learning handles heterogeneous data well. The demo includes this.

**Q: Is this production-ready?**
A: This is a proof of concept. For production, add security, differential privacy, and more robust infrastructure.

---

**Need help?** Check the main [README.md](README.md) for detailed documentation.
