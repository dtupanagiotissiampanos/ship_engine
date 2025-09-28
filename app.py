import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import optimize
from scipy.integrate import solve_ivp
import math
from streamlit_option_menu import option_menu
import altair as alt

# Page configuration
st.set_page_config(
    page_title="Ship Performance & Engine Optimization Dashboard",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
    }
</style>
""", unsafe_allow_html=True)

class ShipPerformanceAnalyzer:
    def __init__(self):
        self.water_density = 1025  # kg/m³ (seawater)
        self.air_density = 1.225   # kg/m³ (air at sea level)
        self.gravity = 9.81        # m/s²
        
    def calculate_drag_coefficient(self, reynolds_number, hull_roughness=0.0001):
        """Calculate drag coefficient based on Reynolds number and hull roughness"""
        if reynolds_number < 1e5:
            return 0.5
        elif reynolds_number < 1e6:
            return 0.3
        else:
            # Blasius solution for turbulent flow
            return 0.074 / (reynolds_number ** 0.2) + hull_roughness
    
    def calculate_reynolds_number(self, velocity, length, kinematic_viscosity=1e-6):
        """Calculate Reynolds number for ship hull"""
        return (velocity * length) / kinematic_viscosity
    
    def calculate_wave_resistance(self, velocity, length, beam, draft):
        """Calculate wave resistance using Froude number"""
        froude_number = velocity / math.sqrt(self.gravity * length)
        
        # Simplified wave resistance calculation
        if froude_number < 0.4:
            wave_resistance_coeff = 0.1 * froude_number**2
        else:
            wave_resistance_coeff = 0.3 * froude_number**3
        
        return wave_resistance_coeff * self.water_density * velocity**2 * beam * draft
    
    def calculate_total_resistance(self, velocity, length, beam, draft, displacement):
        """Calculate total ship resistance"""
        # Frictional resistance
        reynolds = self.calculate_reynolds_number(velocity, length)
        drag_coeff = self.calculate_drag_coefficient(reynolds)
        wetted_surface = 2.6 * math.sqrt(displacement * length)  # Approximate wetted surface
        frictional_resistance = 0.5 * self.water_density * velocity**2 * wetted_surface * drag_coeff
        
        # Wave resistance
        wave_resistance = self.calculate_wave_resistance(velocity, length, beam, draft)
        
        # Air resistance (simplified)
        air_resistance = 0.5 * self.air_density * velocity**2 * beam * draft * 0.1
        
        return frictional_resistance + wave_resistance + air_resistance

class EngineOptimizer:
    def __init__(self):
        self.fuel_consumption_base = 200  # g/kWh
        self.efficiency_curve = np.array([0.3, 0.35, 0.38, 0.4, 0.42, 0.41, 0.39, 0.36])
        self.rpm_range = np.array([500, 750, 1000, 1250, 1500, 1750, 2000, 2250])
        
    def calculate_fuel_consumption(self, power, rpm):
        """Calculate fuel consumption based on power and RPM"""
        # Interpolate efficiency based on RPM
        efficiency = np.interp(rpm, self.rpm_range, self.efficiency_curve)
        
        # Calculate fuel consumption
        fuel_rate = (power * self.fuel_consumption_base) / (efficiency * 1000)  # kg/h
        
        return fuel_rate, efficiency
    
    def optimize_engine_performance(self, required_power, speed_range):
        """Optimize engine performance for given power requirements"""
        optimal_rpm = []
        fuel_consumption = []
        efficiency = []
        
        for speed in speed_range:
            # Find optimal RPM for given power
            rpm_candidates = np.linspace(500, 2250, 100)
            fuel_rates = []
            efficiencies = []
            
            for rpm in rpm_candidates:
                fuel_rate, eff = self.calculate_fuel_consumption(required_power, rpm)
                fuel_rates.append(fuel_rate)
                efficiencies.append(eff)
            
            # Find RPM with best efficiency
            best_idx = np.argmax(efficiencies)
            optimal_rpm.append(rpm_candidates[best_idx])
            fuel_consumption.append(fuel_rates[best_idx])
            efficiency.append(efficiencies[best_idx])
        
        return np.array(optimal_rpm), np.array(fuel_consumption), np.array(efficiency)

def create_sample_data():
    """Generate sample ship performance data"""
    np.random.seed(42)
    
    # Ship parameters
    speeds = np.linspace(5, 25, 50)  # knots
    lengths = [100, 150, 200, 250, 300]  # meters
    beams = [15, 20, 25, 30, 35]  # meters
    drafts = [5, 7, 9, 11, 13]  # meters
    
    data = []
    analyzer = ShipPerformanceAnalyzer()
    optimizer = EngineOptimizer()
    
    for i, speed in enumerate(speeds):
        for j, (length, beam, draft) in enumerate(zip(lengths, beams, drafts)):
            displacement = length * beam * draft * 0.6  # Approximate displacement
            
            # Calculate resistance
            velocity_ms = speed * 0.514  # Convert knots to m/s
            total_resistance = analyzer.calculate_total_resistance(
                velocity_ms, length, beam, draft, displacement
            )
            
            # Calculate required power
            required_power = total_resistance * velocity_ms / 1000  # kW
            
            # Optimize engine performance
            optimal_rpm, fuel_cons, efficiency = optimizer.optimize_engine_performance(
                required_power, [speed]
            )
            
            data.append({
                'Speed_knots': speed,
                'Length_m': length,
                'Beam_m': beam,
                'Draft_m': draft,
                'Displacement_tonnes': displacement,
                'Velocity_ms': velocity_ms,
                'Total_Resistance_N': total_resistance,
                'Required_Power_kW': required_power,
                'Optimal_RPM': optimal_rpm[0],
                'Fuel_Consumption_kg_h': fuel_cons[0],
                'Engine_Efficiency': efficiency[0],
                'Froude_Number': velocity_ms / math.sqrt(9.81 * length),
                'Reynolds_Number': analyzer.calculate_reynolds_number(velocity_ms, length)
            })
    
    return pd.DataFrame(data)

def main():
    # Header
    st.markdown('<h1 class="main-header">🚢 Ship Performance & Engine Optimization Dashboard</h1>', 
                unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        st.image("https://via.placeholder.com/200x100/1f77b4/ffffff?text=SHIP+DASHBOARD", 
                 use_column_width=True)
        
        selected = option_menu(
            menu_title="Navigation",
            options=["Overview", "Fluid Dynamics", "Engine Optimization", "Performance Analysis", "Simulation"],
            icons=["house", "water", "gear", "graph-up", "play-circle"],
            menu_icon="cast",
            default_index=0,
        )
    
    # Load sample data
    if 'ship_data' not in st.session_state:
        with st.spinner("Generating ship performance data..."):
            st.session_state.ship_data = create_sample_data()
    
    # Main content based on selection
    if selected == "Overview":
        show_overview()
    elif selected == "Fluid Dynamics":
        show_fluid_dynamics()
    elif selected == "Engine Optimization":
        show_engine_optimization()
    elif selected == "Performance Analysis":
        show_performance_analysis()
    elif selected == "Simulation":
        show_simulation()

def show_overview():
    st.header("📊 Dashboard Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Data Points",
            value=len(st.session_state.ship_data),
            delta="250"
        )
    
    with col2:
        avg_power = st.session_state.ship_data['Required_Power_kW'].mean()
        st.metric(
            label="Avg Power Required",
            value=f"{avg_power:.1f} kW",
            delta=f"{avg_power*0.05:.1f} kW"
        )
    
    with col3:
        avg_efficiency = st.session_state.ship_data['Engine_Efficiency'].mean()
        st.metric(
            label="Avg Engine Efficiency",
            value=f"{avg_efficiency:.1%}",
            delta=f"{avg_efficiency*0.02:.1%}"
        )
    
    with col4:
        max_speed = st.session_state.ship_data['Speed_knots'].max()
        st.metric(
            label="Max Speed Analyzed",
            value=f"{max_speed:.1f} knots",
            delta="25.0 knots"
        )
    
    # Key insights
    st.subheader("🔍 Key Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Power vs Speed relationship
        fig = px.scatter(
            st.session_state.ship_data, 
            x='Speed_knots', 
            y='Required_Power_kW',
            color='Length_m',
            size='Displacement_tonnes',
            title="Power Requirement vs Speed",
            labels={'Speed_knots': 'Speed (knots)', 'Required_Power_kW': 'Power (kW)'}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Efficiency distribution
        fig = px.histogram(
            st.session_state.ship_data,
            x='Engine_Efficiency',
            nbins=20,
            title="Engine Efficiency Distribution",
            labels={'Engine_Efficiency': 'Efficiency', 'count': 'Frequency'}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Data summary
    st.subheader("📋 Data Summary")
    st.dataframe(st.session_state.ship_data.describe(), use_container_width=True)

def show_fluid_dynamics():
    st.header("🌊 Fluid Dynamics Analysis")
    
    # Parameters input
    col1, col2, col3 = st.columns(3)
    
    with col1:
        ship_length = st.slider("Ship Length (m)", 50, 400, 200)
        ship_beam = st.slider("Ship Beam (m)", 10, 50, 25)
    
    with col2:
        ship_draft = st.slider("Ship Draft (m)", 3, 20, 8)
        water_temp = st.slider("Water Temperature (°C)", 0, 30, 15)
    
    with col3:
        hull_roughness = st.slider("Hull Roughness", 0.0001, 0.001, 0.0003)
        sea_state = st.selectbox("Sea State", ["Calm", "Slight", "Moderate", "Rough"])
    
    # Calculate fluid dynamics parameters
    analyzer = ShipPerformanceAnalyzer()
    speeds = np.linspace(5, 25, 100)
    
    # Calculate resistance components
    displacement = ship_length * ship_beam * ship_draft * 0.6
    velocities = speeds * 0.514
    
    frictional_resistance = []
    wave_resistance = []
    total_resistance = []
    reynolds_numbers = []
    froude_numbers = []
    
    for velocity in velocities:
        reynolds = analyzer.calculate_reynolds_number(velocity, ship_length)
        drag_coeff = analyzer.calculate_drag_coefficient(reynolds, hull_roughness)
        
        wetted_surface = 2.6 * math.sqrt(displacement * ship_length)
        fric_res = 0.5 * analyzer.water_density * velocity**2 * wetted_surface * drag_coeff
        
        wave_res = analyzer.calculate_wave_resistance(velocity, ship_length, ship_beam, ship_draft)
        
        total_res = fric_res + wave_res
        
        frictional_resistance.append(fric_res)
        wave_resistance.append(wave_res)
        total_resistance.append(total_res)
        reynolds_numbers.append(reynolds)
        froude_numbers.append(velocity / math.sqrt(analyzer.gravity * ship_length))
    
    # Create visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Resistance components
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=speeds, y=frictional_resistance, name='Frictional Resistance', line=dict(color='blue')))
        fig.add_trace(go.Scatter(x=speeds, y=wave_resistance, name='Wave Resistance', line=dict(color='red')))
        fig.add_trace(go.Scatter(x=speeds, y=total_resistance, name='Total Resistance', line=dict(color='green')))
        
        fig.update_layout(
            title="Resistance Components vs Speed",
            xaxis_title="Speed (knots)",
            yaxis_title="Resistance (N)",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Dimensionless numbers
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(x=speeds, y=reynolds_numbers, name="Reynolds Number", line=dict(color='purple')),
            secondary_y=False,
        )
        
        fig.add_trace(
            go.Scatter(x=speeds, y=froude_numbers, name="Froude Number", line=dict(color='orange')),
            secondary_y=True,
        )
        
        fig.update_xaxes(title_text="Speed (knots)")
        fig.update_yaxes(title_text="Reynolds Number", secondary_y=False)
        fig.update_yaxes(title_text="Froude Number", secondary_y=True)
        fig.update_layout(title="Dimensionless Numbers vs Speed", height=400)
        
        st.plotly_chart(fig, use_container_width=True)
    
    # 3D visualization of resistance field
    st.subheader("🌊 3D Resistance Field")
    
    # Create meshgrid for 3D plot
    speed_grid = np.linspace(5, 25, 20)
    length_grid = np.linspace(100, 300, 20)
    S, L = np.meshgrid(speed_grid, length_grid)
    
    Z = np.zeros_like(S)
    for i in range(len(speed_grid)):
        for j in range(len(length_grid)):
            velocity = speed_grid[i] * 0.514
            displacement = length_grid[j] * ship_beam * ship_draft * 0.6
            resistance = analyzer.calculate_total_resistance(velocity, length_grid[j], ship_beam, ship_draft, displacement)
            Z[j, i] = resistance / 1000  # Convert to kN
    
    fig = go.Figure(data=[go.Surface(z=Z, x=S, y=L, colorscale='Viridis')])
    fig.update_layout(
        title="Total Resistance Surface (kN)",
        scene=dict(
            xaxis_title="Speed (knots)",
            yaxis_title="Length (m)",
            zaxis_title="Resistance (kN)"
        ),
        height=500
    )
    st.plotly_chart(fig, use_container_width=True)

def show_engine_optimization():
    st.header("⚙️ Engine Optimization")
    
    # Engine parameters
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Engine Configuration")
        engine_type = st.selectbox("Engine Type", ["Diesel", "Gas Turbine", "Hybrid"])
        max_power = st.slider("Maximum Power (kW)", 1000, 50000, 10000)
        fuel_type = st.selectbox("Fuel Type", ["HFO", "MDO", "LNG", "Battery"])
    
    with col2:
        st.subheader("Optimization Parameters")
        target_speed = st.slider("Target Speed (knots)", 10, 30, 20)
        voyage_distance = st.slider("Voyage Distance (nm)", 100, 5000, 1000)
        fuel_price = st.slider("Fuel Price ($/tonne)", 200, 800, 500)
    
    # Calculate optimization
    optimizer = EngineOptimizer()
    analyzer = ShipPerformanceAnalyzer()
    
    # Ship parameters for calculation
    ship_length = 200
    ship_beam = 25
    ship_draft = 8
    displacement = ship_length * ship_beam * ship_draft * 0.6
    
    # Calculate required power for target speed
    target_velocity = target_speed * 0.514
    total_resistance = analyzer.calculate_total_resistance(
        target_velocity, ship_length, ship_beam, ship_draft, displacement
    )
    required_power = total_resistance * target_velocity / 1000
    
    # Optimize engine performance
    speed_range = np.linspace(10, 30, 50)
    optimal_rpm, fuel_consumption, efficiency = optimizer.optimize_engine_performance(
        required_power, speed_range
    )
    
    # Calculate voyage costs
    voyage_time = voyage_distance / target_speed
    total_fuel = fuel_consumption[0] * voyage_time
    voyage_cost = total_fuel * fuel_price / 1000
    
    # Display results
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Required Power", f"{required_power:.0f} kW")
    with col2:
        st.metric("Optimal RPM", f"{optimal_rpm[0]:.0f}")
    with col3:
        st.metric("Fuel Consumption", f"{fuel_consumption[0]:.1f} kg/h")
    with col4:
        st.metric("Voyage Cost", f"${voyage_cost:.0f}")
    
    # Optimization charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Efficiency vs RPM
        fig = px.line(
            x=optimizer.rpm_range, 
            y=optimizer.efficiency_curve,
            title="Engine Efficiency vs RPM",
            labels={'x': 'RPM', 'y': 'Efficiency'}
        )
        fig.add_vline(x=optimal_rpm[0], line_dash="dash", line_color="red", 
                     annotation_text=f"Optimal: {optimal_rpm[0]:.0f} RPM")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Fuel consumption vs speed
        fig = px.line(
            x=speed_range, 
            y=fuel_consumption,
            title="Fuel Consumption vs Speed",
            labels={'x': 'Speed (knots)', 'y': 'Fuel Consumption (kg/h)'}
        )
        fig.add_vline(x=target_speed, line_dash="dash", line_color="red",
                     annotation_text=f"Target: {target_speed} knots")
        st.plotly_chart(fig, use_container_width=True)
    
    # Cost optimization analysis
    st.subheader("💰 Cost Optimization Analysis")
    
    # Calculate costs for different speeds
    speed_options = np.linspace(15, 25, 11)
    costs = []
    times = []
    
    for speed in speed_options:
        time = voyage_distance / speed
        velocity = speed * 0.514
        resistance = analyzer.calculate_total_resistance(velocity, ship_length, ship_beam, ship_draft, displacement)
        power = resistance * velocity / 1000
        
        _, fuel_cons, _ = optimizer.optimize_engine_performance(power, [speed])
        fuel_cost = fuel_cons[0] * time * fuel_price / 1000
        
        costs.append(fuel_cost)
        times.append(time)
    
    # Create cost optimization chart
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Scatter(x=speed_options, y=costs, name="Fuel Cost", line=dict(color='blue')),
        secondary_y=False,
    )
    
    fig.add_trace(
        go.Scatter(x=speed_options, y=times, name="Voyage Time", line=dict(color='red')),
        secondary_y=True,
    )
    
    fig.update_xaxes(title_text="Speed (knots)")
    fig.update_yaxes(title_text="Fuel Cost ($)", secondary_y=False)
    fig.update_yaxes(title_text="Voyage Time (hours)", secondary_y=True)
    fig.update_layout(title="Cost vs Time Optimization")
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Find optimal speed
    optimal_speed_idx = np.argmin(costs)
    optimal_speed = speed_options[optimal_speed_idx]
    optimal_cost = costs[optimal_speed_idx]
    
    st.success(f"🎯 Optimal Speed: {optimal_speed:.1f} knots (Cost: ${optimal_cost:.0f})")

def show_performance_analysis():
    st.header("📈 Performance Analysis")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        length_filter = st.slider("Filter by Length (m)", 
                                 int(st.session_state.ship_data['Length_m'].min()),
                                 int(st.session_state.ship_data['Length_m'].max()),
                                 (100, 300))
    
    with col2:
        speed_filter = st.slider("Filter by Speed (knots)",
                                int(st.session_state.ship_data['Speed_knots'].min()),
                                int(st.session_state.ship_data['Speed_knots'].max()),
                                (10, 20))
    
    with col3:
        efficiency_filter = st.slider("Filter by Efficiency",
                                     float(st.session_state.ship_data['Engine_Efficiency'].min()),
                                     float(st.session_state.ship_data['Engine_Efficiency'].max()),
                                     (0.3, 0.45))
    
    # Apply filters
    filtered_data = st.session_state.ship_data[
        (st.session_state.ship_data['Length_m'] >= length_filter[0]) &
        (st.session_state.ship_data['Length_m'] <= length_filter[1]) &
        (st.session_state.ship_data['Speed_knots'] >= speed_filter[0]) &
        (st.session_state.ship_data['Speed_knots'] <= speed_filter[1]) &
        (st.session_state.ship_data['Engine_Efficiency'] >= efficiency_filter[0]) &
        (st.session_state.ship_data['Engine_Efficiency'] <= efficiency_filter[1])
    ]
    
    st.info(f"Showing {len(filtered_data)} data points out of {len(st.session_state.ship_data)} total")
    
    # Performance metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_power = filtered_data['Required_Power_kW'].mean()
        st.metric("Average Power", f"{avg_power:.0f} kW")
    
    with col2:
        avg_efficiency = filtered_data['Engine_Efficiency'].mean()
        st.metric("Average Efficiency", f"{avg_efficiency:.1%}")
    
    with col3:
        avg_fuel = filtered_data['Fuel_Consumption_kg_h'].mean()
        st.metric("Average Fuel Consumption", f"{avg_fuel:.1f} kg/h")
    
    with col4:
        power_per_tonne = (filtered_data['Required_Power_kW'] / filtered_data['Displacement_tonnes']).mean()
        st.metric("Power per Tonne", f"{power_per_tonne:.2f} kW/t")
    
    # Advanced visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Correlation heatmap
        numeric_cols = ['Speed_knots', 'Length_m', 'Beam_m', 'Draft_m', 
                       'Required_Power_kW', 'Engine_Efficiency', 'Fuel_Consumption_kg_h']
        corr_matrix = filtered_data[numeric_cols].corr()
        
        fig = px.imshow(corr_matrix, 
                       text_auto=True, 
                       aspect="auto",
                       title="Performance Parameters Correlation")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 3D scatter plot
        fig = px.scatter_3d(
            filtered_data,
            x='Speed_knots',
            y='Length_m',
            z='Required_Power_kW',
            color='Engine_Efficiency',
            size='Displacement_tonnes',
            title="3D Performance Analysis",
            labels={'Speed_knots': 'Speed (knots)', 'Length_m': 'Length (m)', 'Required_Power_kW': 'Power (kW)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Performance trends
    st.subheader("📊 Performance Trends")
    
    # Group by speed and calculate averages
    speed_groups = filtered_data.groupby('Speed_knots').agg({
        'Required_Power_kW': 'mean',
        'Engine_Efficiency': 'mean',
        'Fuel_Consumption_kg_h': 'mean',
        'Froude_Number': 'mean'
    }).reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Power trend
        fig = px.line(speed_groups, x='Speed_knots', y='Required_Power_kW',
                     title="Power Requirement Trend")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Efficiency trend
        fig = px.line(speed_groups, x='Speed_knots', y='Engine_Efficiency',
                     title="Efficiency Trend")
        st.plotly_chart(fig, use_container_width=True)
    
    # Statistical analysis
    st.subheader("📋 Statistical Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Performance Statistics**")
        st.dataframe(filtered_data[numeric_cols].describe(), use_container_width=True)
    
    with col2:
        st.write("**Top Performing Configurations**")
        top_performers = filtered_data.nlargest(10, 'Engine_Efficiency')[
            ['Speed_knots', 'Length_m', 'Required_Power_kW', 'Engine_Efficiency', 'Fuel_Consumption_kg_h']
        ]
        st.dataframe(top_performers, use_container_width=True)

def show_simulation():
    st.header("🎮 Ship Performance Simulation")
    
    # Simulation parameters
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Ship Configuration")
        sim_length = st.slider("Ship Length (m)", 50, 400, 200, key="sim_length")
        sim_beam = st.slider("Ship Beam (m)", 10, 50, 25, key="sim_beam")
        sim_draft = st.slider("Ship Draft (m)", 3, 20, 8, key="sim_draft")
    
    with col2:
        st.subheader("Simulation Parameters")
        initial_speed = st.slider("Initial Speed (knots)", 0, 30, 15, key="initial_speed")
        target_speed = st.slider("Target Speed (knots)", 5, 35, 25, key="target_speed")
        simulation_time = st.slider("Simulation Time (hours)", 1, 24, 8, key="sim_time")
    
    # Run simulation
    if st.button("🚀 Run Simulation", type="primary"):
        with st.spinner("Running simulation..."):
            # Initialize
            analyzer = ShipPerformanceAnalyzer()
            optimizer = EngineOptimizer()
            
            displacement = sim_length * sim_beam * sim_draft * 0.6
            time_steps = np.linspace(0, simulation_time, 100)
            speeds = []
            powers = []
            fuel_consumptions = []
            efficiencies = []
            
            # Simple acceleration simulation
            for t in time_steps:
                # Gradual speed increase
                current_speed = initial_speed + (target_speed - initial_speed) * (t / simulation_time)
                speeds.append(current_speed)
                
                # Calculate power requirement
                velocity = current_speed * 0.514
                resistance = analyzer.calculate_total_resistance(
                    velocity, sim_length, sim_beam, sim_draft, displacement
                )
                power = resistance * velocity / 1000
                powers.append(power)
                
                # Calculate engine performance
                optimal_rpm, fuel_cons, efficiency = optimizer.optimize_engine_performance(power, [current_speed])
                fuel_consumptions.append(fuel_cons[0])
                efficiencies.append(efficiency[0])
            
            # Create simulation results
            simulation_data = pd.DataFrame({
                'Time_hours': time_steps,
                'Speed_knots': speeds,
                'Power_kW': powers,
                'Fuel_Consumption_kg_h': fuel_consumptions,
                'Efficiency': efficiencies
            })
            
            # Display results
            st.success("✅ Simulation completed successfully!")
            
            # Simulation metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Final Speed", f"{speeds[-1]:.1f} knots")
            with col2:
                st.metric("Max Power", f"{max(powers):.0f} kW")
            with col3:
                total_fuel = sum(fuel_consumptions) * (simulation_time / 100)
                st.metric("Total Fuel", f"{total_fuel:.1f} kg")
            with col4:
                avg_efficiency = np.mean(efficiencies)
                st.metric("Avg Efficiency", f"{avg_efficiency:.1%}")
            
            # Simulation charts
            col1, col2 = st.columns(2)
            
            with col1:
                # Speed and power over time
                fig = make_subplots(specs=[[{"secondary_y": True}]])
                
                fig.add_trace(
                    go.Scatter(x=time_steps, y=speeds, name="Speed", line=dict(color='blue')),
                    secondary_y=False,
                )
                
                fig.add_trace(
                    go.Scatter(x=time_steps, y=powers, name="Power", line=dict(color='red')),
                    secondary_y=True,
                )
                
                fig.update_xaxes(title_text="Time (hours)")
                fig.update_yaxes(title_text="Speed (knots)", secondary_y=False)
                fig.update_yaxes(title_text="Power (kW)", secondary_y=True)
                fig.update_layout(title="Speed and Power Over Time")
                
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Fuel consumption and efficiency
                fig = make_subplots(specs=[[{"secondary_y": True}]])
                
                fig.add_trace(
                    go.Scatter(x=time_steps, y=fuel_consumptions, name="Fuel Consumption", line=dict(color='green')),
                    secondary_y=False,
                )
                
                fig.add_trace(
                    go.Scatter(x=time_steps, y=efficiencies, name="Efficiency", line=dict(color='orange')),
                    secondary_y=True,
                )
                
                fig.update_xaxes(title_text="Time (hours)")
                fig.update_yaxes(title_text="Fuel Consumption (kg/h)", secondary_y=False)
                fig.update_yaxes(title_text="Efficiency", secondary_y=True)
                fig.update_layout(title="Fuel Consumption and Efficiency")
                
                st.plotly_chart(fig, use_container_width=True)
            
            # Simulation data table
            st.subheader("📊 Simulation Data")
            st.dataframe(simulation_data, use_container_width=True)
            
            # Download simulation data
            csv = simulation_data.to_csv(index=False)
            st.download_button(
                label="📥 Download Simulation Data",
                data=csv,
                file_name="ship_simulation_data.csv",
                mime="text/csv"
            )

if __name__ == "__main__":
    main()
