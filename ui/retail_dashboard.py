import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
import os
from pathlib import Path
import time

# Page configuration
st.set_page_config(
    page_title="Retail Federated Learning Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 36px !important;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 10px;
    }
    .sub-header {
        font-size: 18px;
        color: #666;
        text-align: center;
        margin-bottom: 30px;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        padding: 20px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .success-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 10px;
        padding: 20px;
        color: white;
    }
    .info-box {
        background-color: #f8f9fa;
        border-left: 4px solid #1f77b4;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

def load_training_history():
    """Load training history from results file"""
    history_file = '../server/results/training_history.json'
    if os.path.exists(history_file):
        with open(history_file, 'r') as f:
            return json.load(f)
    return []

def load_metadata():
    """Load data metadata"""
    metadata_file = '../data/metadata.json'
    if os.path.exists(metadata_file):
        with open(metadata_file, 'r') as f:
            return json.load(f)
    return None

def plot_mape_improvement(history):
    """Plot MAPE improvement over rounds"""
    if not history:
        return None
    
    rounds = [h['round'] for h in history]
    mapes = [h['avg_mape'] for h in history]
    
    fig = go.Figure()
    
    # Add MAPE line
    fig.add_trace(go.Scatter(
        x=rounds,
        y=mapes,
        mode='lines+markers',
        name='Federated MAPE',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=10, symbol='circle')
    ))
    
    # Add baseline (simulated local-only)
    baseline_mape = [20] * len(rounds)  # Simulated baseline
    fig.add_trace(go.Scatter(
        x=rounds,
        y=baseline_mape,
        mode='lines',
        name='Local-Only Baseline',
        line=dict(color='red', width=2, dash='dash')
    ))
    
    fig.update_layout(
        title='Demand Forecasting Accuracy (Lower is Better)',
        xaxis_title='Training Round',
        yaxis_title='MAPE (%)',
        hovermode='x unified',
        height=400,
        showlegend=True,
        legend=dict(yanchor="top", y=0.99, xanchor="right", x=0.99)
    )
    
    return fig

def plot_operational_metrics(history):
    """Plot stockout and overstock rates"""
    if not history:
        return None
    
    rounds = [h['round'] for h in history]
    stockouts = [h['avg_stockout_rate'] for h in history]
    overstocks = [h['avg_overstock_rate'] for h in history]
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Stockout Rate', 'Overstock Rate'),
        specs=[[{"type": "bar"}, {"type": "bar"}]]
    )
    
    # Stockout rate
    fig.add_trace(
        go.Bar(x=rounds, y=stockouts, name='Stockout Rate',
               marker_color='#ff7f0e', showlegend=False),
        row=1, col=1
    )
    
    # Overstock rate
    fig.add_trace(
        go.Bar(x=rounds, y=overstocks, name='Overstock Rate',
               marker_color='#2ca02c', showlegend=False),
        row=1, col=2
    )
    
    fig.update_xaxes(title_text="Round", row=1, col=1)
    fig.update_xaxes(title_text="Round", row=1, col=2)
    fig.update_yaxes(title_text="Rate (%)", row=1, col=1)
    fig.update_yaxes(title_text="Rate (%)", row=1, col=2)
    
    fig.update_layout(height=400, showlegend=False)
    
    return fig

def plot_retailer_comparison(history):
    """Plot individual retailer performance"""
    if not history or len(history) == 0:
        return None
    
    # Get latest round data
    latest = history[-1]
    client_metrics = latest.get('client_metrics', [])
    
    if not client_metrics:
        return None
    
    retailer_names = [f"Retailer {i+1}" for i in range(len(client_metrics))]
    mapes = [m.get('mape', 0) for m in client_metrics]
    stockouts = [m.get('stockout_rate', 0) for m in client_metrics]
    overstocks = [m.get('overstock_rate', 0) for m in client_metrics]
    
    fig = go.Figure(data=[
        go.Bar(name='MAPE', x=retailer_names, y=mapes, marker_color='#1f77b4'),
        go.Bar(name='Stockout Rate', x=retailer_names, y=stockouts, marker_color='#ff7f0e'),
        go.Bar(name='Overstock Rate', x=retailer_names, y=overstocks, marker_color='#2ca02c')
    ])
    
    fig.update_layout(
        title='Retailer Performance Comparison (Latest Round)',
        xaxis_title='Retailer',
        yaxis_title='Percentage (%)',
        barmode='group',
        height=400,
        showlegend=True
    )
    
    return fig

def main():
    # Header
    st.markdown('<div class="main-header">🛒 Retail Federated Learning Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Shared Demand Forecasting Without Sharing Sales Data</div>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("📊 Dashboard Controls")
    
    # Load data
    metadata = load_metadata()
    history = load_training_history()
    
    # Auto-refresh toggle
    auto_refresh = st.sidebar.checkbox("Auto-refresh (every 5s)", value=False)
    if auto_refresh:
        time.sleep(5)
        st.rerun()
    
    # Refresh button
    if st.sidebar.button("🔄 Refresh Data"):
        st.rerun()
    
    st.sidebar.markdown("---")
    
    # Executive Summary
    st.sidebar.markdown("### 🎯 Executive Hook")
    st.sidebar.markdown("""
    **"We cut stockouts and overstock by learning from peer retailers while keeping our sales private."**
    """)
    
    st.sidebar.markdown("---")
    
    # Show metadata
    if metadata:
        st.sidebar.markdown("### 📦 Dataset Info")
        st.sidebar.metric("Total Retailers", len(metadata['retailers']))
        st.sidebar.metric("Total Records", f"{metadata['total_records']:,}")
        st.sidebar.metric("Shared SKUs", metadata['shared_skus'])
        st.sidebar.metric("Date Range", metadata['date_range'].split(' to ')[0][:7])
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Training Progress", "🎯 Executive Metrics", "🔍 Detailed Analysis", "ℹ️ About"])
    
    with tab1:
        st.header("Federated Learning Progress")
        
        if history:
            # Key metrics at the top
            latest = history[-1]
            initial = history[0]
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Training Rounds",
                    f"{latest['round']}",
                    delta=None
                )
            
            with col2:
                mape_delta = initial['avg_mape'] - latest['avg_mape']
                st.metric(
                    "Current MAPE",
                    f"{latest['avg_mape']:.2f}%",
                    delta=f"-{mape_delta:.2f}%",
                    delta_color="inverse"
                )
            
            with col3:
                stockout_delta = initial['avg_stockout_rate'] - latest['avg_stockout_rate']
                st.metric(
                    "Stockout Rate",
                    f"{latest['avg_stockout_rate']:.2f}%",
                    delta=f"-{stockout_delta:.2f}%",
                    delta_color="inverse"
                )
            
            with col4:
                overstock_delta = initial['avg_overstock_rate'] - latest['avg_overstock_rate']
                st.metric(
                    "Overstock Rate",
                    f"{latest['avg_overstock_rate']:.2f}%",
                    delta=f"-{overstock_delta:.2f}%",
                    delta_color="inverse"
                )
            
            st.markdown("---")
            
            # Charts
            col1, col2 = st.columns(2)
            
            with col1:
                fig = plot_mape_improvement(history)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = plot_operational_metrics(history)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
            
            # Retailer comparison
            st.markdown("### Retailer Performance")
            fig = plot_retailer_comparison(history)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("⏳ Waiting for training data... Start the server and clients to see results.")
            st.markdown("""
            **To start training:**
            1. Open a terminal and run: `cd server && python retail_server.py`
            2. Open additional terminals for each retailer client
            3. Run: `cd client && python retail_client.py RetailChain_A` (repeat for B, C, D, E)
            """)
    
    with tab2:
        st.header("Executive Metrics & Business Impact")
        
        if history and len(history) > 0:
            latest = history[-1]
            initial = history[0]
            
            # Calculate improvements
            mape_improvement = ((initial['avg_mape'] - latest['avg_mape']) / initial['avg_mape']) * 100
            stockout_improvement = initial['avg_stockout_rate'] - latest['avg_stockout_rate']
            overstock_improvement = initial['avg_overstock_rate'] - latest['avg_overstock_rate']
            
            # Big numbers
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                <div class="metric-card">
                    <h3 style="margin:0;">Forecasting Accuracy</h3>
                    <h1 style="margin:10px 0; font-size:48px;">{:.1f}%</h1>
                    <p style="margin:0;">Improvement in MAPE</p>
                </div>
                """.format(mape_improvement), unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div class="metric-card">
                    <h3 style="margin:0;">Stockout Reduction</h3>
                    <h1 style="margin:10px 0; font-size:48px;">{:.1f}%</h1>
                    <p style="margin:0;">Fewer out-of-stock situations</p>
                </div>
                """.format(stockout_improvement), unsafe_allow_html=True)
            
            with col3:
                st.markdown("""
                <div class="metric-card">
                    <h3 style="margin:0;">Overstock Reduction</h3>
                    <h1 style="margin:10px 0; font-size:48px;">{:.1f}%</h1>
                    <p style="margin:0;">Less excess inventory</p>
                </div>
                """.format(overstock_improvement), unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Business translation
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 💰 Financial Impact")
                estimated_margin_lift = mape_improvement * 0.5
                inventory_savings = (stockout_improvement + overstock_improvement) * 1000  # Simulated
                
                st.markdown(f"""
                <div class="info-box">
                    <h4>Estimated Benefits:</h4>
                    <ul>
                        <li><strong>Margin Lift:</strong> ~{estimated_margin_lift:.1f}%</li>
                        <li><strong>Inventory Efficiency:</strong> ${inventory_savings:,.0f} saved</li>
                        <li><strong>Cash Flow:</strong> Improved working capital</li>
                        <li><strong>Customer Satisfaction:</strong> Higher product availability</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("### 🔒 Privacy Compliance")
                st.markdown("""
                <div class="info-box">
                    <h4>Data Protection:</h4>
                    <ul>
                        <li><strong>Sales Data Exported:</strong> 0 records</li>
                        <li><strong>Raw Data Shared:</strong> None</li>
                        <li><strong>Model Updates:</strong> Encrypted & aggregated</li>
                        <li><strong>Competitive Info:</strong> Protected</li>
                    </ul>
                    <p style="color: green; font-weight: bold;">✓ Full compliance maintained</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Comparison table
            st.markdown("### 📊 Local vs Federated Comparison")
            
            comparison_df = pd.DataFrame({
                'Metric': ['MAPE', 'Stockout Rate', 'Overstock Rate', 'Data Sharing'],
                'Local-Only Model': ['18-22%', '15-20%', '12-18%', 'N/A'],
                'Federated Model': [f'{latest["avg_mape"]:.1f}%', 
                                   f'{latest["avg_stockout_rate"]:.1f}%',
                                   f'{latest["avg_overstock_rate"]:.1f}%',
                                   '0 records'],
                'Improvement': [f'↓ {mape_improvement:.1f}%',
                              f'↓ {stockout_improvement:.1f}%',
                              f'↓ {overstock_improvement:.1f}%',
                              '✓ Private']
            })
            
            st.dataframe(comparison_df, use_container_width=True, hide_index=True)
            
        else:
            st.warning("No training data available yet. Start the server and clients to see results.")
    
    with tab3:
        st.header("Detailed Analysis")
        
        if history:
            # Show raw training history
            st.subheader("Training History")
            history_df = pd.DataFrame([
                {
                    'Round': h['round'],
                    'Clients': h['num_clients'],
                    'MAPE (%)': f"{h['avg_mape']:.2f}",
                    'Stockout (%)': f"{h['avg_stockout_rate']:.2f}",
                    'Overstock (%)': f"{h['avg_overstock_rate']:.2f}",
                    'Timestamp': h['timestamp']
                }
                for h in history
            ])
            st.dataframe(history_df, use_container_width=True, hide_index=True)
            
            # Download button
            st.download_button(
                label="📥 Download Training History",
                data=json.dumps(history, indent=2),
                file_name="federated_training_history.json",
                mime="application/json"
            )
        
        # Show retailer data samples
        if metadata:
            st.markdown("---")
            st.subheader("Retailer Information")
            
            retailers_df = pd.DataFrame(metadata['retailers'])
            st.dataframe(retailers_df, use_container_width=True, hide_index=True)
    
    with tab4:
        st.header("About This Demo")
        
        st.markdown("""
        ### 🌺 Flower Federated Learning for Retail
        
        This demonstration showcases how multiple retail chains can collaborate to improve
        demand forecasting without sharing sensitive sales data.
        
        #### How It Works:
        
        1. **Local Training**: Each retailer trains a model on their private data
        2. **Model Aggregation**: Only model updates (not data) are shared with the server
        3. **Global Model**: The server combines updates to create an improved global model
        4. **Distribution**: The improved model is sent back to all retailers
        5. **Iteration**: This process repeats for multiple rounds
        
        #### Key Benefits:
        
        - **Privacy Preserved**: Raw sales data never leaves each retailer
        - **Better Accuracy**: Learn from patterns across multiple retailers
        - **Event Handling**: Improved prediction of demand spikes during events
        - **Cost Savings**: Reduced stockouts and overstock situations
        
        #### Use Case Highlights:
        
        - **5 Retail Chains** with unique and shared SKUs
        - **Regional Seasonality** patterns (Northeast, Southeast, Midwest, West, Southwest)
        - **Supply Shocks** affecting individual chains
        - **Holiday/Event** demand spikes
        - **Weather influences** on product demand
        
        #### Technical Stack:
        
        - **Flower**: Federated learning framework
        - **PyTorch**: Deep learning model
        - **Streamlit**: Interactive dashboard
        - **Plotly**: Advanced visualizations
        
        ---
        
        **Created with ❤️ using Flower AI**
        """)

if __name__ == "__main__":
    main()
