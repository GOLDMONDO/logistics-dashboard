# src/dashboard.py

# --- Imports ---
# Import the Dash framework and its core components
import dash
from dash import dcc, html, Input, Output, callback
# Import Plotly Express for creating standard plots like box, bar, scatter
import plotly.express as px
# Import plotly.graph_objects for more advanced plot features if needed (like add_hline)
import plotly.graph_objects as go
# Import pandas for data manipulation
import pandas as pd

# Import your custom functions from the local src module
from src.data_processing import load_and_clean_data
from src.anomaly_detection import detect_delays, detect_stock_issues

# --- Carga de Datos ---
# Load the logistics data from the CSV file into a pandas DataFrame
# This happens once when the script is first run (when the module is imported)
df = load_and_clean_data('data/logistics_data.csv')

# Initialize the Dash application instance
app = dash.Dash(__name__)

# --- Layout del Dashboard ---
# Define the structure and components of the dashboard's user interface
app.layout = html.Div([
    # Main title of the dashboard, centered
    html.H1("Interactive Logistics Dashboard", style={'textAlign': 'center'}),

    # --- Filter Section ---
    # Container for the City filter
    html.Div([
        html.Label("Filter by City:"),
        # Dropdown component for selecting cities
        dcc.Dropdown(
            # Unique ID for this component, used by callbacks
            id='city-dropdown',
            # Options list: create a dict {'label': display_name, 'value': actual_value} for each unique city
            options=[{'label': city, 'value': city} for city in df['delivery_city'].unique()],
            # Default value when the dashboard loads: all unique cities (as a list, because multi=True)
            value=df['delivery_city'].unique().tolist(),
            # Allow selecting multiple cities
            multi=True
        ),
    ], style={'width': '48%', 'display': 'inline-block'}), # CSS style to make it take 48% width and align inline

    # Container for the Vehicle filter
    html.Div([
        html.Label("Filter by Vehicle:"),
        dcc.Dropdown(
            id='vehicle-dropdown',
            options=[{'label': veh, 'value': veh} for veh in df['vehicle_assigned'].unique()],
            value=df['vehicle_assigned'].unique().tolist(), # Default: all vehicles
            multi=True
        ),
    ], style={'width': '48%', 'float': 'right', 'display': 'inline-block'}), # Aligns this filter to the right

    # Container for the Status filter
    html.Div([
        html.Label("Filter by Status:"),
        dcc.Dropdown(
            id='status-dropdown',
            options=[{'label': stat, 'value': stat} for stat in df['status'].unique()],
            value=df['status'].unique().tolist(), # Default: all statuses
            multi=True
        ),
    ], style={'width': '48%', 'display': 'inline-block'}), # Placed below the other two

    # Container to display a summary of the currently applied filters
    html.Div(id='output-container'),

    # Graph component for Delivery Times plot
    dcc.Graph(id='delivery-times-plot'),

    # Graph component for Warehouse Efficiency plot
    dcc.Graph(id='warehouse-efficiency-plot'),

    # Graph component for the Route Map plot (will be updated by the callback)
    dcc.Graph(id='route-map-plot'),

    # A horizontal line for visual separation
    html.Hr(),

    # Container to display the summary of detected anomalies
    html.Div(id='anomaly-summary')

])

# --- Callback Principal ---
# Define the callback function that updates the dashboard based on filter selections
# The outputs are the properties of the components that will change
# The inputs are the properties of the components that trigger the callback
@callback(
    # List of outputs: the figures of the three graphs and the children of the two HTML divs
    [Output('delivery-times-plot', 'figure'),
     Output('warehouse-efficiency-plot', 'figure'),
     Output('route-map-plot', 'figure'),
     Output('anomaly-summary', 'children'),
     Output('output-container', 'children')],
    # List of inputs: the 'value' property of the three dropdowns
    [Input('city-dropdown', 'value'),
     Input('vehicle-dropdown', 'value'),
     Input('status-dropdown', 'value')]
)
def update_dashboard(selected_cities, selected_vehicles, selected_statuses):
    """
    This function is called whenever the values in the city, vehicle, or status dropdowns change.
    It filters the data based on the selections and returns updated figures and summaries.
    """
    # --- Data Filtering ---
    # Create a new DataFrame containing only the rows that match the selected filters
    filtered_df = df[
        df['delivery_city'].isin(selected_cities) &
        df['vehicle_assigned'].isin(selected_vehicles) &
        df['status'].isin(selected_statuses)
    ]

    # --- Chart 1: Delivery Times by State ---
    # Check if the filtered DataFrame is empty or has no valid delivery times
    if filtered_df.empty or filtered_df['actual_delivery_time'].isna().all():
        fig1 = px.scatter(title="Delivery Times: No valid data to plot")

    else:
        fig1 = px.box(filtered_df, x='status', y='actual_delivery_time',
              title='Actual Delivery Times by Order Status',
              labels={'actual_delivery_time': 'Delivery Time (Days)', 'status': 'Status'})

    # --- Chart 2: Warehouse Efficiency by City ---
    # Check if the filtered DataFrame is empty or has no valid efficiency scores
    if filtered_df.empty or filtered_df['warehouse_efficiency_score'].isna().all():
        # If no valid data, create a placeholder scatter plot
        fig2 = px.scatter(title="Warehouse Efficiency: No valid data to plot")
    else:
        # Calculate the average efficiency score for each city in the filtered data
        avg_efficiency = filtered_df.groupby('delivery_city')['warehouse_efficiency_score'].mean().reset_index()
        # Create a bar chart showing average efficiency per city
        fig2 = px.bar(avg_efficiency, x='delivery_city', y='warehouse_efficiency_score',
                     title='Average Warehouse Efficiency by City',
                     labels={'warehouse_efficiency_score': 'Avg Efficiency Score', 'delivery_city': 'City'})

    # --- Figure 3: Route Map ---
    # --- Gráfico 3: Mapa de Rutas ---
    # Use a try-except block to handle potential errors when creating the map plot safely
    try:
        # Check if the filtered DataFrame is empty or if the latitude/longitude columns contain invalid data (NaN)
        if filtered_df.empty or (filtered_df['delivery_lat'].isna()).any() or (
        filtered_df['delivery_lon'].isna()).any():
            # If no valid coordinates/data, create a placeholder scatter plot
            fig3 = px.scatter(title='Route Map: No valid coordinates or data to plot')
        else:
            # Group the filtered data by city, latitude, longitude, and status to count orders per location/status
            grouped = filtered_df.groupby(['delivery_city', 'delivery_lat', 'delivery_lon', 'status'],
                                          as_index=False).size()
            # Rename the column created by .size() from 'size' to 'count'
            map_data = grouped.rename(columns={'size': 'count'})

            # Create the scatter map plot using Plotly Express
            fig3 = px.scatter_mapbox(
                map_data,  # Use the grouped data
                lat='delivery_lat',  # Use the 'delivery_lat' column for latitude
                lon='delivery_lon',  # Use the 'delivery_lon' column for longitude
                color='status',  # Color points based on the 'status' column
                size='count',  # Size points based on the 'count' column (number of orders)
                hover_name='delivery_city',  # Show the city name on hover
                # Define what to show on hover (city is already shown by hover_name)
                hover_data={
                    'delivery_lat': False,  # Don't show latitude in hover
                    'delivery_lon': False,  # Don't show longitude in hover
                    'count': True,  # Show the count of orders
                    'status': True  # Show the status
                },
                title='Delivery Locations by Status',  # Title for the map plot
                zoom=3,  # Initial zoom level for the map
                height=500  # Height of the map plot in pixels
            )
            # Update the layout to use the OpenStreetMap style (doesn't require a Mapbox token)
            fig3.update_layout(mapbox_style="open-street-map")

    # Catch any exception that occurs during the creation of the map plot
    except Exception as e:
        # Print a clear message to the console where the script is running (e.g., PyCharm terminal)
        print("--- ERROR CAPTURED IN FIG3 ---")  # Identifies where the error occurred
        print(f"Error creating map plot: {e}")  # Prints the specific error message
        # Return a placeholder scatter plot as a fallback if the map creation fails
        fig3 = px.scatter(
            title=f'Route Map: Error rendering map - {str(e)[:50]}...')  # Shows the error in the plot title

    # --- Summary of Anomalies ---
    # Use the imported functions to find delayed orders and potential stock issues in the filtered data
    delayed_orders = detect_delays(filtered_df)
    stock_issues = detect_stock_issues(filtered_df)
    # Count the number of rows in each resulting DataFrame
    delay_count = len(delayed_orders)
    stock_issue_count = len(stock_issues)

    # Create a Dash HTML component (Div) containing the anomaly summary text
    anomaly_summary = html.Div([
        html.H4("Anomaly Summary for Filtered Data"), # Subtitle
        html.P(f"Delayed Orders: {delay_count}"), # Paragraph with delay count
        html.P(f"Potential Stock Issues: {stock_issue_count}") # Paragraph with stock issue count
    ])

    # --- Text of Applied Filters ---
    # Create a string summarizing the currently selected filters
    output_text = f"Showing data for Cities: {selected_cities}, Vehicles: {selected_vehicles}, Statuses: {selected_statuses}"

    # --- Return ---
    # Return the updated figures and HTML components to update the dashboard
    return fig1, fig2, fig3, anomaly_summary, output_text

# Note: The actual running of the server is handled by run.py
# The if __name__ == '__main__': app.run(...) block is not needed here.