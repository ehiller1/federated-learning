import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import time
import os
from pathlib import Path
import subprocess
import threading
import signal
import sys

# Page configuration
st.set_page_config(
    page_title="Flower FL Dashboard",
    page_icon="🌺",
    layout="wide",
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {font-size: 24px !important;}
    .metric-card {background-color: #f8f9fa; border-radius: 10px; padding: 15px; margin-bottom: 15px;}
    .stProgress > div > div > div > div {background-color: #4CAF50;}
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("🌺 Flower FL Dashboard")
st.sidebar.markdown("### Federated Learning Monitoring")

# Server controls
st.sidebar.markdown("### Server Controls")
server_status = st.sidebar.empty()
client_count = st.sidebar.empty()

# Main content
st.title("Federated Learning Dashboard")
st.markdown("Monitor the federated learning process in real-time")

# Metrics
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Rounds Completed", "0/3")
with col2:
    st.metric("Global Accuracy", "-")
with col3:
    st.metric("Training Loss", "-")

# Progress bar
progress_bar = st.progress(0)
status_text = st.empty()

# Client metrics
expander = st.expander("Client Metrics")
with expander:
    client_metrics = pd.DataFrame(columns=["Client ID", "Accuracy", "Loss"])
    metrics_placeholder = st.empty()
    metrics_placeholder.table(client_metrics)

# Logs
expander = st.expander("Training Logs")
with expander:
    log_container = st.empty()
    logs = []

def update_logs(message):
    logs.append(f"[{time.strftime('%H:%M:%S')}] {message}")
    log_container.code("\n".join(logs[-10:]), language="bash")

def start_server():
    server_process = subprocess.Popen(
        ["python", "server.py"],
        cwd=os.path.join(os.path.dirname(__file__), "../server"),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        universal_newlines=True,
    )
    
    update_logs("Server started on 0.0.0.0:8080")
    
    # Read output in a separate thread
    def read_output():
        for line in iter(server_process.stdout.readline, ''):
            update_logs(line.strip())
    
    threading.Thread(target=read_output, daemon=True).start()
    return server_process

def start_client(client_id):
    client_process = subprocess.Popen(
        ["python", "client.py"],
        cwd=os.path.join(os.path.dirname(__file__), "../client"),
        env={**os.environ, "CLIENT_ID": str(client_id)},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        universal_newlines=True,
    )
    
    update_logs(f"Client {client_id} started")
    return client_process

def main():
    # Initialize state
    if 'server_process' not in st.session_state:
        st.session_state.server_process = None
    if 'client_processes' not in st.session_state:
        st.session_state.client_processes = []
    if 'running' not in st.session_state:
        st.session_state.running = False

    # Server controls
    if st.sidebar.button("🚀 Start Server") and not st.session_state.running:
        st.session_state.server_process = start_server()
        st.session_state.running = True
        st.rerun()
    
    if st.sidebar.button("🛑 Stop Server") and st.session_state.running:
        if st.session_state.server_process:
            st.session_state.server_process.terminate()
            st.session_state.server_process = None
        for proc in st.session_state.client_processes:
            proc.terminate()
        st.session_state.client_processes = []
        st.session_state.running = False
        update_logs("Server and all clients stopped")
        st.rerun()
    
    # Client controls
    if st.sidebar.button("➕ Add Client") and st.session_state.running:
        client_id = len(st.session_state.client_processes) + 1
        client_process = start_client(client_id)
        st.session_state.client_processes.append(client_process)
        st.rerun()
    
    # Update UI
    if st.session_state.running:
        server_status.success("🟢 Server is running")
    else:
        server_status.warning("🔴 Server is stopped")
    
    client_count.metric("Active Clients", len(st.session_state.client_processes))
    
    # Simulate updates (in a real app, this would come from the server)
    if st.session_state.running:
        for i in range(1, 4):
            progress_bar.progress(i/3)
            time.sleep(1)
            status_text.text(f"Training round {i}/3...")
            
            # Update metrics (simulated)
            with col1:
                st.metric("Rounds Completed", f"{i}/3")
            with col2:
                st.metric("Global Accuracy", f"{min(95, 70 + i*10)}%")
            with col3:
                st.metric("Training Loss", f"{0.5 - (i*0.1):.3f}")
            
            # Update client metrics (simulated)
            client_data = []
            for j, _ in enumerate(st.session_state.client_processes, 1):
                client_data.append({
                    "Client ID": f"Client {j}",
                    "Accuracy": f"{min(95, 65 + i*10 + j*5)}%",
                    "Loss": f"{0.5 - (i*0.1) + (j*0.02):.3f}"
                })
            
            with expander:
                metrics_placeholder.table(pd.DataFrame(client_data))
            
            time.sleep(1)

if __name__ == "__main__":
    main()
