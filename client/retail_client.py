import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset
import flwr as fl
from typing import Dict, List, Tuple
import sys
import os
import json
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

# Demand Forecasting Neural Network
class DemandForecastNet(nn.Module):
    def __init__(self, input_size=7):
        super(DemandForecastNet, self).__init__()
        self.fc1 = nn.Linear(input_size, 128)
        self.bn1 = nn.BatchNorm1d(128)
        self.dropout1 = nn.Dropout(0.3)
        
        self.fc2 = nn.Linear(128, 64)
        self.bn2 = nn.BatchNorm1d(64)
        self.dropout2 = nn.Dropout(0.2)
        
        self.fc3 = nn.Linear(64, 32)
        self.bn3 = nn.BatchNorm1d(32)
        self.dropout3 = nn.Dropout(0.1)
        
        self.fc4 = nn.Linear(32, 1)

    def forward(self, x):
        x = F.relu(self.bn1(self.fc1(x)))
        x = self.dropout1(x)
        
        x = F.relu(self.bn2(self.fc2(x)))
        x = self.dropout2(x)
        
        x = F.relu(self.bn3(self.fc3(x)))
        x = self.dropout3(x)
        
        x = self.fc4(x)
        return x

def get_parameters(net) -> List[np.ndarray]:
    return [val.cpu().numpy() for _, val in net.state_dict().items()]

def set_parameters(net, parameters: List[np.ndarray]) -> None:
    params_dict = zip(net.state_dict().keys(), parameters)
    state_dict = {k: torch.Tensor(v) for k, v in params_dict}
    net.load_state_dict(state_dict, strict=True)

def calculate_mape(y_true, y_pred):
    """Calculate Mean Absolute Percentage Error"""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    # Avoid division by zero
    mask = y_true != 0
    return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100

def calculate_stockout_rate(y_true, y_pred, safety_stock=1.2):
    """Simulate stockout rate based on predictions"""
    # If predicted demand * safety factor < actual demand, it's a stockout
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    stocked = y_pred * safety_stock
    stockouts = np.sum(stocked < y_true)
    return (stockouts / len(y_true)) * 100

def calculate_overstock_rate(y_true, y_pred, threshold=1.5):
    """Simulate overstock rate based on predictions"""
    # If predicted demand * threshold > actual demand, it's overstock
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    overstocked = np.sum(y_pred > y_true * threshold)
    return (overstocked / len(y_true)) * 100

class RetailDataLoader:
    def __init__(self, retailer_name, data_dir='../data'):
        self.retailer_name = retailer_name
        self.data_dir = data_dir
        self.scaler_X = StandardScaler()
        self.scaler_y = StandardScaler()
        
    def load_data(self):
        """Load and preprocess retail data"""
        filepath = os.path.join(self.data_dir, f"{self.retailer_name}.csv")
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Data file not found: {filepath}")
        
        df = pd.read_csv(filepath)
        
        # Feature engineering
        df['day_of_week'] = pd.to_datetime(df['date']).dt.dayofweek
        df['month'] = pd.to_datetime(df['date']).dt.month
        
        # Select features
        feature_cols = ['sales', 'price', 'is_promo', 'weather_index', 
                       'is_holiday', 'is_event_week', 'day_of_week']
        
        X = df[feature_cols].values
        y = df['next_week_demand'].values.reshape(-1, 1)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Normalize features
        X_train = self.scaler_X.fit_transform(X_train)
        X_test = self.scaler_X.transform(X_test)
        
        # Normalize targets
        y_train = self.scaler_y.fit_transform(y_train)
        y_test_scaled = self.scaler_y.transform(y_test)
        
        # Convert to PyTorch tensors
        X_train_tensor = torch.FloatTensor(X_train)
        y_train_tensor = torch.FloatTensor(y_train)
        X_test_tensor = torch.FloatTensor(X_test)
        y_test_tensor = torch.FloatTensor(y_test_scaled)
        
        # Create DataLoaders
        train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
        test_dataset = TensorDataset(X_test_tensor, y_test_tensor)
        
        train_loader = DataLoader(train_dataset, batch_size=128, shuffle=True)
        test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False)
        
        # Keep original y_test for MAPE calculation
        self.y_test_original = y_test.flatten()
        
        print(f"✓ Loaded {len(df)} records for {self.retailer_name}")
        print(f"  Training samples: {len(X_train)}")
        print(f"  Test samples: {len(X_test)}")
        
        return train_loader, test_loader

class RetailFlowerClient(fl.client.NumPyClient):
    def __init__(self, net, trainloader, testloader, retailer_name, data_loader):
        self.net = net
        self.trainloader = trainloader
        self.testloader = testloader
        self.retailer_name = retailer_name
        self.data_loader = data_loader
        self.round_num = 0

    def get_parameters(self, config):
        return get_parameters(self.net)

    def fit(self, parameters, config):
        set_parameters(self.net, parameters)
        self.round_num += 1
        
        # Train the model
        train_loss = train(self.net, self.trainloader, epochs=3)
        
        # Evaluate
        metrics = self.evaluate_detailed()
        
        print(f"\n{'='*60}")
        print(f"{self.retailer_name} - Round {self.round_num}")
        print(f"{'='*60}")
        print(f"Training Loss: {train_loss:.4f}")
        print(f"MAPE: {metrics['mape']:.2f}%")
        print(f"Stockout Rate: {metrics['stockout_rate']:.2f}%")
        print(f"Overstock Rate: {metrics['overstock_rate']:.2f}%")
        print(f"{'='*60}\n")
        
        return get_parameters(self.net), len(self.trainloader.dataset), metrics

    def evaluate(self, parameters, config):
        set_parameters(self.net, parameters)
        loss, mape = test(self.net, self.testloader, self.data_loader)
        return float(loss), len(self.testloader.dataset), {"mape": float(mape)}
    
    def evaluate_detailed(self):
        """Detailed evaluation with retail metrics"""
        self.net.eval()
        y_true = []
        y_pred = []
        
        with torch.no_grad():
            for X_batch, y_batch in self.testloader:
                outputs = self.net(X_batch)
                y_true.extend(y_batch.cpu().numpy())
                y_pred.extend(outputs.cpu().numpy())
        
        # Inverse transform predictions to original scale
        y_true = np.array(y_true).reshape(-1, 1)
        y_pred = np.array(y_pred).reshape(-1, 1)
        
        y_true_original = self.data_loader.scaler_y.inverse_transform(y_true).flatten()
        y_pred_original = self.data_loader.scaler_y.inverse_transform(y_pred).flatten()
        
        # Calculate metrics
        mape = calculate_mape(y_true_original, y_pred_original)
        stockout = calculate_stockout_rate(y_true_original, y_pred_original)
        overstock = calculate_overstock_rate(y_true_original, y_pred_original)
        
        return {
            'mape': float(mape),
            'stockout_rate': float(stockout),
            'overstock_rate': float(overstock),
        }

def train(net, trainloader, epochs: int):
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(net.parameters(), lr=0.001)
    net.train()
    
    total_loss = 0
    for epoch in range(epochs):
        epoch_loss = 0
        for X_batch, y_batch in trainloader:
            optimizer.zero_grad()
            outputs = net(X_batch)
            loss = criterion(outputs, y_batch)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item()
        total_loss += epoch_loss / len(trainloader)
    
    return total_loss / epochs

def test(net, testloader, data_loader):
    criterion = nn.MSELoss()
    net.eval()
    
    test_loss = 0
    y_true = []
    y_pred = []
    
    with torch.no_grad():
        for X_batch, y_batch in testloader:
            outputs = net(X_batch)
            loss = criterion(outputs, y_batch)
            test_loss += loss.item()
            
            y_true.extend(y_batch.cpu().numpy())
            y_pred.extend(outputs.cpu().numpy())
    
    # Inverse transform for MAPE calculation
    y_true = np.array(y_true).reshape(-1, 1)
    y_pred = np.array(y_pred).reshape(-1, 1)
    
    y_true_original = data_loader.scaler_y.inverse_transform(y_true).flatten()
    y_pred_original = data_loader.scaler_y.inverse_transform(y_pred).flatten()
    
    mape = calculate_mape(y_true_original, y_pred_original)
    
    return test_loss / len(testloader), mape

def main():
    if len(sys.argv) < 2:
        print("Usage: python retail_client.py <retailer_name>")
        print("Available retailers: RetailChain_A, RetailChain_B, RetailChain_C, RetailChain_D, RetailChain_E")
        sys.exit(1)
    
    retailer_name = sys.argv[1]
    
    print(f"\n{'='*60}")
    print(f"Starting Flower Client for {retailer_name}")
    print(f"{'='*60}\n")
    
    # Load data
    data_loader = RetailDataLoader(retailer_name)
    trainloader, testloader = data_loader.load_data()
    
    # Initialize the model
    net = DemandForecastNet(input_size=7)
    
    print(f"\nModel Architecture:")
    print(net)
    print(f"\nTotal parameters: {sum(p.numel() for p in net.parameters())}")
    
    # Start Flower client
    client = RetailFlowerClient(net, trainloader, testloader, retailer_name, data_loader)
    fl.client.start_numpy_client(
        server_address="127.0.0.1:8080",
        client=client
    )

if __name__ == "__main__":
    main()
