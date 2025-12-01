# Interactive Logistics Dashboard

This project provides an interactive web-based dashboard for monitoring logistics operations, including delivery routes, times, and warehouse efficiency. It also detects common issues like delays and potential stock problems.

## Features

- Interactive filtering by city, vehicle, and order status.
- Visualizations for delivery times and warehouse efficiency.
- Detection and summary of delivery delays and potential stock issues.
- Built using Python and Plotly Dash.

## Setup

1.  Clone the repository:
    ```bash
    git clone https://github.com/YOUR_USERNAME/logistics-dashboard.git
    cd logistics-dashboard
    ```
2.  Create a virtual environment (recommended):
    ```bash
    python -m venv venv
    ```
3.  Activate the virtual environment:
    - On Windows:
      ```bash
      venv\Scripts\activate
      ```
    - On Linux/macOS:
      ```bash
      source venv/bin/activate
      ```
4.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
5.  Generate sample data:
    ```bash
    python src/generate_data.py
    ```
6.  Run the dashboard:
    ```bash
    python run.py
    ```
7.  Open your browser and go to the URL shown in the console (typically `http://127.0.0.1:8050`).

## Project Structure

```
logistics_dashboard/
├── assets/
├── data/
│ └── logistics_data.csv
├── src/
│ ├── generate_data.py
│ ├── data_processing.py
│ ├── anomaly_detection.py
│ └── dashboard.py
├── .gitignore
├── requirements.txt
├── README.md
└── run.py
```

## Dependencies

- `pandas`
- `plotly`
- `dash`

## License

MIT