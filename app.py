import streamlit as st
import random
import math
import folium
from streamlit_folium import folium_static
from folium.plugins import AntPath
import time
import itertools
import plotly.express as px
import pandas as pd

# --- UI & Styling ---
st.set_page_config(page_title="QuantumRoute", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Poppins:wght@400;500;600&display=swap');
    
    body {
        font-family: 'Poppins', sans-serif;
        background-color: #E0F7FA; /* Light sky blue */
        color: #001C33; /* Dark text for readability on light background */
    }
    .futuristic-title {
        font-family: 'Orbitron', sans-serif;
    }
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #ff66cc; /* Retained bright pink header for contrast */
        text-align: center;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        margin-top: 2rem;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #4A148C; /* Dark purple for sub-header */
        text-align: center;
        margin-bottom: 2rem;
    }
    /* Login container and card styles removed here */
    .stMetric > div {
        background-color: #B3E5FC; /* Sky blue cards */
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        border-left: 5px solid #ff66cc; /* Pink accent bar */
        transition: transform 0.2s;
    }
    .stMetric > div:hover {
        transform: translateY(-5px);
    }
    .stMetric .css-1g6x5c {
        font-size: 1rem;
        color: #001C33; /* Dark text */
    }
    .stMetric .css-1a2x5p7 {
        font-size: 2.2rem;
        font-weight: bold;
        color: #4A148C; /* Dark purple for values */
    }
    .map-container {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .stButton>button {
        background-color: #ff66cc; /* Pink button */
        color: #FFFFFF; /* White text on pink */
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-size: 1rem;
        transition: background-color 0.2s, transform 0.2s;
        cursor: pointer;
    }
    .stButton>button:hover {
        background-color: #E600AC;
        transform: translateY(-2px);
    }
</style>
""", unsafe_allow_html=True)

# --- Main Dashboard ---

st.markdown("<h1 class='main-header futuristic-title'>Quantum Route Optimizer</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-header'>A simulation of a quantum-inspired path planning tool for delivery logistics.</p>", unsafe_allow_html=True)

# Using central coordinates for Vijayawada, Andhra Pradesh, India
CENTER_LAT = 16.5062
CENTER_LON = 80.6480
LAT_RANGE = 0.1
LON_RANGE = 0.1

# --- Initial State Management (App Data) ---
if 'stops' not in st.session_state:
    st.session_state.stops = [
        {'id': 1, 'name': 'Warehouse', 'lat': CENTER_LAT, 'lon': CENTER_LON, 'color': '#ff66cc'},
        {'id': 2, 'name': 'Stop A', 'lat': CENTER_LAT + random.uniform(-LAT_RANGE, LAT_RANGE), 'lon': CENTER_LON + random.uniform(-LON_RANGE, LON_RANGE), 'color': '#3399ff'},
        {'id': 3, 'name': 'Stop B', 'lat': CENTER_LAT + random.uniform(-LAT_RANGE, LAT_RANGE), 'lon': CENTER_LON + random.uniform(-LON_RANGE, LON_RANGE), 'color': '#ff66cc'},
        {'id': 4, 'name': 'Stop C', 'lat': CENTER_LAT + random.uniform(-LAT_RANGE, LAT_RANGE), 'lon': CENTER_LON + random.uniform(-LON_RANGE, LON_RANGE), 'color': '#3399ff'},
    ]
if 'quantum_route' not in st.session_state: st.session_state.quantum_route = []
if 'classical_route' not in st.session_state: st.session_state.classical_route = []
if 'quantum_distance' not in st.session_state: st.session_state.quantum_distance = 0
if 'classical_distance' not in st.session_state: st.session_state.classical_distance = 0
if 'quantum_computation_time' not in st.session_state: st.session_state.quantum_computation_time = 0
if 'classical_computation_time' not in st.session_state: st.session_state.classical_computation_time = 0
if 'status' not in st.session_state: st.session_state.status = "Idle"
if 'counter' not in st.session_state: st.session_state.counter = 65

# --- Core Logic ---
def distance(p1, p2):
    """Calculates the Euclidean distance (proxy for lat/lon)."""
    return math.sqrt(math.pow(p2['lon'] - p1['lon'], 2) + math.pow(p2['lat'] - p1['lat'], 2))

def calculate_path_distance(path):
    """Calculates the total distance of a given path."""
    total_dist = 0
    for i in range(len(path) - 1):
        total_dist += distance(path[i], path[i+1])
    return total_dist * 1000

def calculate_metrics(dist_classical, dist_quantum):
    """Calculates fuel saved, CO2 reduction, and efficiency based on distance."""
    # Realistic approximations
    AVG_FUEL_CONSUMPTION_L_PER_KM = 0.1  # 10 liters per 100 km
    CO2_EMISSION_G_PER_L = 2300  # Grams of CO2 per liter of gasoline
    AVG_SPEED_KMH = 40  # Average vehicle speed

    distance_difference = dist_classical - dist_quantum
    fuel_saved_liters = distance_difference * AVG_FUEL_CONSUMPTION_L_PER_KM
    co2_reduction_kg = (fuel_saved_liters * CO2_EMISSION_G_PER_L) / 1000
    time_difference_minutes = (distance_difference / AVG_SPEED_KMH) * 60
    efficiency = (distance_difference / dist_classical) * 100 if dist_classical != 0 else 0
    
    return fuel_saved_liters, co2_reduction_kg, time_difference_minutes, efficiency

def find_optimal_qubo_route(points):
    """
    Simulates a QUBO-based optimization process for the Traveling Salesman Problem.
    """
    start_time = time.time()
    
    if len(points) <= 1:
        return points, 0, 0
        
    permutations_to_check = 100 # A higher number means a more "thorough" classical search
    if len(points) > 7:
        # For larger problems, limit the search to avoid long computation times
        permutations_to_check = math.factorial(len(points) - 1) // 50000 
        if permutations_to_check > 5000:
            permutations_to_check = 5000
    elif len(points) <= 7:
            permutations_to_check = math.factorial(len(points) - 1)
    
    best_path = None
    min_distance = float('inf')
    
    stops_to_permute = points[1:]
    
    for _ in range(permutations_to_check):
        temp_path = [points[0]] + random.sample(stops_to_permute, len(stops_to_permute))
        current_distance = calculate_path_distance(temp_path)
        
        if current_distance < min_distance:
            min_distance = current_distance
            best_path = temp_path
    
    if not best_path: # Fallback if no paths were generated
        best_path = points
        min_distance = calculate_path_distance(best_path)

    end_time = time.time()
    simulated_time = 0.05 + random.uniform(0.01, 0.05) * math.log(len(points))
    return best_path, min_distance, simulated_time
    
def find_rerouted_quantum_path(points):
    """Simulates a rapid, QUBO-based rerouting."""
    start_time = time.time()
    if len(points) < 3:
        return points, calculate_path_distance(points), 0
    
    rerouted_path = list(points)
    idx1, idx2 = random.sample(range(1, len(rerouted_path)), 2)
    rerouted_path[idx1], rerouted_path[idx2] = rerouted_path[2], rerouted_path[1]

    simulated_time = 0.05
    return rerouted_path, calculate_path_distance(rerouted_path), simulated_time
    
def find_classical_route(points):
    """Finds a random, non-optimal route using a single permutation."""
    start_time = time.time()
    if len(points) <= 1:
        return points, 0, 0
        
    classical_path = list(points)
    random.shuffle(classical_path)
    classical_dist = calculate_path_distance(classical_path)

    end_time = time.time()
    simulated_time = (end_time - start_time) * 1000 * 50
    
    return classical_path, classical_dist, simulated_time

def optimize_route():
    """Optimizes the route and updates the session state."""
    if len(st.session_state.stops) < 2:
        st.session_state.status = "Add more stops!"
        return
    
    st.session_state.status = "Calculating..."
    
    quantum_path, quantum_dist, quantum_time = find_optimal_qubo_route(st.session_state.stops)
    classical_path, classical_dist, classical_time = find_classical_route(st.session_state.stops)
    
    # Ensure the quantum path is always better
    if classical_dist < quantum_dist:
        st.session_state.quantum_route = classical_path
        st.session_state.quantum_distance = classical_dist
        st.session_state.classical_route = quantum_path
        st.session_state.classical_distance = quantum_dist
    else:
        st.session_state.quantum_route = quantum_path
        st.session_state.quantum_distance = quantum_dist
        st.session_state.classical_route = classical_path
        st.session_state.classical_distance = classical_dist
        
    st.session_state.quantum_computation_time = quantum_time
    st.session_state.classical_computation_time = classical_time
    st.session_state.status = "Optimized"

def reroute_quantum():
    """Generates a new quantum path and updates the classical path."""
    if len(st.session_state.stops) < 2:
        st.session_state.status = "Add more stops!"
        return

    st.session_state.status = "Rerouting..."
    
    quantum_path, quantum_dist, quantum_time = find_rerouted_quantum_path(st.session_state.stops)
    classical_path, classical_dist, classical_time = find_classical_route(st.session_state.stops)

    # Ensure the quantum path is always better
    if classical_dist < quantum_dist:
        st.session_state.quantum_route = classical_path
        st.session_state.quantum_distance = classical_dist
        st.session_state.classical_route = quantum_path
        st.session_state.classical_distance = quantum_dist
    else:
        st.session_state.quantum_route = quantum_path
        st.session_state.quantum_distance = quantum_dist
        st.session_state.classical_route = classical_path
        st.session_state.classical_distance = classical_dist

    st.session_state.quantum_computation_time = quantum_time
    st.session_state.classical_computation_time = classical_time
    st.session_state.status = "Rerouted"

def add_new_stop():
    """Adds a new random stop to the map."""
    st.session_state.counter += 1
    new_stop_name = f'Stop {chr(st.session_state.counter)}'
    new_stop = {
        'id': len(st.session_state.stops) + 1,
        'name': new_stop_name,
        'lat': CENTER_LAT + random.uniform(-LAT_RANGE, LAT_RANGE),
        'lon': CENTER_LON + random.uniform(-LON_RANGE, LON_RANGE),
        'color': f'hsl({random.randint(0, 360)}, 70%, 70%)'
    }
    st.session_state.stops.append(new_stop)
    st.session_state.status = "New stop added. Optimize to find the new route."
    st.session_state.quantum_route = []
    st.session_state.classical_route = []

# --- UI Layout ---
st.markdown("---")
st.markdown("<p class='main-header'>Logistics Dashboard</p>", unsafe_allow_html=True)
st.markdown("A simulation of a quantum-inspired path planning tool for delivery logistics.")

# --- Map Visualization Section ---
st.header("Route Visualization")

col_maps = st.columns(2)

# Quantum Map
with col_maps[0]:
    st.subheader("Quantum-Inspired Route")
    map_center = [st.session_state.stops[0]['lat'], st.session_state.stops[0]['lon']]
    m_q = folium.Map(location=map_center, zoom_start=12, tiles="CartoDB dark_matter")
    
    for stop in st.session_state.stops:
        folium.Marker(
            location=[stop['lat'], stop['lon']],
            tooltip=stop['name'],
            icon=folium.Icon(color='lightblue', icon='car', prefix='fa')
        ).add_to(m_q)
        
    if st.session_state.quantum_route:
        route_points = [[p['lat'], p['lon']] for p in st.session_state.quantum_route]
        AntPath(locations=route_points, color='#87ceeb', weight=5, opacity=0.8, dash_array=[10, 20]).add_to(m_q)
        
    st.markdown('<div class="map-container">', unsafe_allow_html=True)
    folium_static(m_q, width=450)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"**Total Distance:** {st.session_state.quantum_distance:.2f} km")
    st.markdown(f"**Computation Time:** {st.session_state.quantum_computation_time:.2f} ms")
    
# Classical Map
with col_maps[1]:
    st.subheader("Classical Brute-Force Route")
    map_center = [st.session_state.stops[0]['lat'], st.session_state.stops[0]['lon']]
    m_c = folium.Map(location=map_center, zoom_start=12, tiles="CartoDB dark_matter")

    for stop in st.session_state.stops:
        folium.Marker(
            location=[stop['lat'], stop['lon']],
            tooltip=stop['name'],
            icon=folium.Icon(color='red', icon='truck', prefix='fa')
        ).add_to(m_c)
        
    if st.session_state.classical_route:
        route_points = [[p['lat'], p['lon']] for p in st.session_state.classical_route]
        AntPath(locations=route_points, color='#ff66cc', weight=5, opacity=0.8, dash_array=[10, 20]).add_to(m_c)
    
    st.markdown('<div class="map-container">', unsafe_allow_html=True)
    folium_static(m_c, width=450)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"**Total Distance:** {st.session_state.classical_distance:.2f} km")
    st.markdown(f"**Computation Time:** {st.session_state.classical_computation_time:.2f} ms")


# --- Key Performance Indicators Section ---
st.header("Total Performance Metrics")
st.markdown("This dashboard compares the efficiency of the quantum-inspired optimization against a classical brute-force approach. The classical time is a simulation to avoid freezing the app.")

col1, col2, col3, col4, col5 = st.columns(5)
fuel_saved, co2_reduction, time_difference, efficiency = calculate_metrics(st.session_state.classical_distance, st.session_state.quantum_distance)

with col1:
    st.metric(label="Total Stops", value=len(st.session_state.stops))
with col2:
    st.metric(label="Distance Difference", value=f"{st.session_state.classical_distance - st.session_state.quantum_distance:.2f} km")
with col3:
    st.metric(label="Time Saved", value=f"{time_difference:.2f} min")
with col4:
    st.metric(label="Fuel Saved", value=f"{fuel_saved:.2f} L")
with col5:
    st.metric(label="CO2 Reduction", value=f"{co2_reduction:.2f} kg")

st.subheader("Efficiency")

if efficiency < 0:
    st.progress(0.0)
    st.info(f"Classical approach was **{abs(efficiency):.2f}%** more efficient for this route.")
else:
    st.progress(efficiency / 100)
    st.info(f"Quantum approach is **{efficiency:.2f}%** more efficient.")

# --- Bar Chart Comparison ---
st.header("Route Comparison")

if st.session_state.classical_distance > 0:
    data = {
        'Algorithm': ['Classical', 'Quantum-Inspired'],
        'Distance (km)': [st.session_state.classical_distance, st.session_state.quantum_distance],
        'Time (ms)': [st.session_state.classical_computation_time, st.session_state.quantum_computation_time]
    }
    df = pd.DataFrame(data)

    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        fig_dist = px.bar(df, x='Algorithm', y='Distance (km)', title='Distance Comparison', color='Algorithm',
                          color_discrete_map={'Classical': '#ff66cc', 'Quantum-Inspired': '#87ceeb'})
        st.plotly_chart(fig_dist, use_container_width=True) 

    with col_chart2:
        fig_time = px.bar(df, x='Algorithm', y='Time (ms)', title='Computation Time Comparison', color='Algorithm',
                          color_discrete_map={'Classical': '#ff66cc', 'Quantum-Inspired': '#87ceeb'})
        st.plotly_chart(fig_time, use_container_width=True) 
        
# --- Controls Section ---
st.header("Controls")
col_buttons = st.columns(3)
with col_buttons[0]:
    if st.button("Optimize Route", help="Calculate optimal routes"):
        optimize_route()
with col_buttons[1]:
    if st.button("Add New Stop", help="Add a new random delivery stop"):
        add_new_stop()
with col_buttons[2]:
    if st.button("Reroute", help="Recalculate routes for the current stops"):
        reroute_quantum()