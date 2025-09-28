# 🚢 Ship Performance & Engine Optimization Dashboard

A comprehensive data analysis dashboard for ship performance analysis, fluid dynamics calculations, and engine optimization using Python and Streamlit.

## Features

### 🌊 Fluid Dynamics Analysis
- **Resistance Calculations**: Frictional, wave, and air resistance components
- **Dimensionless Numbers**: Reynolds and Froude number calculations
- **3D Visualization**: Interactive resistance surface plots
- **Real-time Parameter Adjustment**: Hull geometry and environmental conditions

### ⚙️ Engine Optimization
- **Performance Curves**: Engine efficiency vs RPM analysis
- **Fuel Consumption Modeling**: Optimized fuel consumption calculations
- **Cost Optimization**: Voyage cost vs time analysis
- **Multi-engine Support**: Diesel, gas turbine, and hybrid configurations

### 📈 Performance Analysis
- **Statistical Analysis**: Comprehensive performance metrics
- **Correlation Analysis**: Parameter relationship visualization
- **3D Scatter Plots**: Multi-dimensional performance analysis
- **Filtering Capabilities**: Dynamic data filtering and analysis

### 🎮 Simulation Engine
- **Real-time Simulation**: Ship performance over time
- **Acceleration Modeling**: Speed and power progression
- **Fuel Consumption Tracking**: Real-time fuel usage monitoring
- **Data Export**: CSV download functionality

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd cursor_check
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the dashboard:
```bash
streamlit run app.py
```

## Usage

### Navigation
The dashboard features a multi-page interface with the following sections:

- **Overview**: Dashboard summary and key insights
- **Fluid Dynamics**: Resistance calculations and flow analysis
- **Engine Optimization**: Performance optimization and cost analysis
- **Performance Analysis**: Statistical analysis and trend visualization
- **Simulation**: Real-time ship performance simulation

### Key Parameters

#### Ship Configuration
- **Length**: Ship length in meters (50-400m)
- **Beam**: Ship beam in meters (10-50m)
- **Draft**: Ship draft in meters (3-20m)
- **Displacement**: Calculated automatically

#### Environmental Conditions
- **Water Temperature**: 0-30°C
- **Hull Roughness**: 0.0001-0.001
- **Sea State**: Calm, Slight, Moderate, Rough

#### Engine Parameters
- **Engine Type**: Diesel, Gas Turbine, Hybrid
- **Maximum Power**: 1000-50000 kW
- **Fuel Type**: HFO, MDO, LNG, Battery

## Technical Details

### Fluid Dynamics Calculations

#### Resistance Components
1. **Frictional Resistance**: Based on Reynolds number and hull roughness
2. **Wave Resistance**: Calculated using Froude number
3. **Air Resistance**: Simplified air drag calculation

#### Dimensionless Numbers
- **Reynolds Number**: Re = (V × L) / ν
- **Froude Number**: Fr = V / √(g × L)

### Engine Optimization

#### Performance Modeling
- **Efficiency Curves**: RPM-based efficiency optimization
- **Fuel Consumption**: Power and efficiency-based calculations
- **Cost Analysis**: Voyage cost optimization

#### Optimization Algorithm
- **RPM Optimization**: Finding optimal RPM for given power requirements
- **Speed Optimization**: Cost vs time trade-off analysis
- **Fuel Efficiency**: Maximizing efficiency while meeting power demands

## Data Structure

The dashboard generates and analyzes the following parameters:

- **Speed**: Ship speed in knots
- **Power**: Required power in kW
- **Resistance**: Total resistance in Newtons
- **Efficiency**: Engine efficiency (0-1)
- **Fuel Consumption**: Fuel consumption in kg/h
- **RPM**: Optimal engine RPM
- **Froude Number**: Dimensionless speed parameter
- **Reynolds Number**: Flow regime indicator

## Visualization Features

### Interactive Charts
- **Plotly Integration**: Interactive 2D and 3D plots
- **Real-time Updates**: Dynamic parameter adjustment
- **Multiple Chart Types**: Scatter, line, surface, and heatmap plots

### 3D Visualizations
- **Resistance Surfaces**: 3D resistance field visualization
- **Performance Scatter**: Multi-dimensional performance analysis
- **Parameter Relationships**: Interactive 3D correlation analysis

## Simulation Capabilities

### Real-time Simulation
- **Time-based Analysis**: Performance over time
- **Acceleration Modeling**: Speed progression simulation
- **Fuel Tracking**: Real-time fuel consumption monitoring
- **Data Export**: CSV download for further analysis

### Simulation Parameters
- **Initial Speed**: Starting speed in knots
- **Target Speed**: Desired final speed
- **Simulation Time**: Duration in hours
- **Time Steps**: 100 data points per simulation

## Performance Metrics

### Key Performance Indicators
- **Power per Tonne**: Efficiency metric
- **Fuel Consumption Rate**: Operational cost indicator
- **Engine Efficiency**: Performance optimization metric
- **Resistance Coefficient**: Hydrodynamic efficiency

### Statistical Analysis
- **Descriptive Statistics**: Mean, median, standard deviation
- **Correlation Analysis**: Parameter relationships
- **Trend Analysis**: Performance over speed ranges
- **Top Performers**: Best performing configurations

## Future Enhancements

### Planned Features
- **Machine Learning Integration**: Predictive performance modeling
- **Advanced Hull Forms**: Multiple hull type support
- **Weather Integration**: Real-time weather data
- **Route Optimization**: Voyage planning capabilities
- **Emission Analysis**: Environmental impact assessment

### Technical Improvements
- **Database Integration**: Persistent data storage
- **API Connectivity**: Real-time data feeds
- **Advanced Simulations**: CFD integration
- **Mobile Optimization**: Responsive design improvements

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- **Streamlit**: For the excellent web framework
- **Plotly**: For interactive visualization capabilities
- **SciPy**: For scientific computing functions
- **Pandas**: For data manipulation and analysis

## Support

For questions, issues, or contributions, please:
- Open an issue on GitHub
- Contact the development team
- Check the documentation for common solutions

---

**Built with ❤️ for maritime engineering and data analysis**
