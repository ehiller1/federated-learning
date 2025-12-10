#!/bin/bash

# Retail Federated Learning Demo Runner
# This script helps you run the complete demo

echo "🛒 Retail Federated Learning Demo"
echo "=================================="
echo ""

# Check if data exists
if [ ! -d "data" ]; then
    echo "📊 Generating retail data..."
    python data_generator.py
    echo ""
fi

echo "Choose an option:"
echo "1. Start Dashboard (UI)"
echo "2. Start Server"
echo "3. Start Client (RetailChain_A)"
echo "4. Start Client (RetailChain_B)"
echo "5. Start Client (RetailChain_C)"
echo "6. Start Client (RetailChain_D)"
echo "7. Start Client (RetailChain_E)"
echo "8. Run Complete Demo (Dashboard + Server + 2 Clients)"
echo ""
read -p "Enter your choice (1-8): " choice

case $choice in
    1)
        echo "🎨 Starting Dashboard..."
        cd ui && streamlit run retail_dashboard.py
        ;;
    2)
        echo "🌺 Starting Server..."
        cd server && python retail_server.py
        ;;
    3)
        echo "🏪 Starting RetailChain_A Client..."
        cd client && python retail_client.py RetailChain_A
        ;;
    4)
        echo "🏪 Starting RetailChain_B Client..."
        cd client && python retail_client.py RetailChain_B
        ;;
    5)
        echo "🏪 Starting RetailChain_C Client..."
        cd client && python retail_client.py RetailChain_C
        ;;
    6)
        echo "🏪 Starting RetailChain_D Client..."
        cd client && python retail_client.py RetailChain_D
        ;;
    7)
        echo "🏪 Starting RetailChain_E Client..."
        cd client && python retail_client.py RetailChain_E
        ;;
    8)
        echo "🚀 Starting Complete Demo..."
        echo "Please open separate terminals and run:"
        echo "  Terminal 1: cd server && python retail_server.py"
        echo "  Terminal 2: cd client && python retail_client.py RetailChain_A"
        echo "  Terminal 3: cd client && python retail_client.py RetailChain_B"
        echo "  Terminal 4: cd ui && streamlit run retail_dashboard.py"
        echo ""
        echo "Or use the run_all.sh script to start everything automatically."
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac
