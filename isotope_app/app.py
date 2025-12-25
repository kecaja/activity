import streamlit as st
import json
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import datetime
import os

# Set page configuration
st.set_page_config(page_title="Radioactive Isotope Decay Visualizer", layout="wide")

# Get the directory where the script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_FILE = os.path.join(SCRIPT_DIR, 'isotopes.json')

@st.cache_data
def load_database():
    try:
        with open(DATABASE_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        st.error(f"Error: {DATABASE_FILE} not found. Please ensure the database file exists.")
        return {}

def find_isotope(user_input, db):
    # Normalized search (simple for now since we use selectbox)
    if user_input in db:
        return user_input, db[user_input]
    return None, None

def format_num(val):
    """Formats a number to a readable string without scientific notation."""
    if val is None:
        return "N/A"
    # Use commas for thousands and 4 decimal places
    # If the number is extremely small, we might still want to see something
    if 0 < abs(val) < 0.0001:
        return f"{val:.10f}".rstrip('0').rstrip('.')
    return f"{val:,.4f}".rstrip('0').rstrip('.')

def main():
    st.title("Radioactive Isotope Decay Visualizer")
    
    db = load_database()
    
    if not db:
        return

    # Sidebar for inputs
    with st.sidebar:
        st.header("Settings")
        
        # Isotope Selection
        isotope_options = sorted(list(db.keys()))
        selected_isotope = st.selectbox("Select Isotope", options=isotope_options, index=isotope_options.index("C-14") if "C-14" in isotope_options else 0)
        
        iso_name, half_life_years = find_isotope(selected_isotope, db)
        
        if iso_name:
            st.info(f"**Half-life:** {format_num(half_life_years)} years")
        
        # Initial Activity
        a0 = st.number_input("Initial Activity (Bq)", min_value=0.0, value=1000.0, step=10.0)
        
        # Date Range
        today = datetime.date.today()
        min_date = datetime.date(1, 1, 1)
        max_date = datetime.date(9999, 12, 31)
        
        start_date = st.date_input("Start Date", value=today, min_value=min_date, max_value=max_date)
        default_end = today + datetime.timedelta(days=365)
        end_date = st.date_input("Finish Date", value=default_end, min_value=min_date, max_value=max_date)

    # Main content area
    if iso_name and start_date and end_date:
        if end_date <= start_date:
            st.error("Error: Finish date must be after Start date.")
        else:
            # Calculate duration
            delta_days = (end_date - start_date).days
            duration_years = delta_days / 365.25
            
            # Calculation
            t_years = np.linspace(0, duration_years, 500)
            activity = a0 * (0.5 ** (t_years / half_life_years))
            t_dates = [start_date + datetime.timedelta(days=(y * 365.25)) for y in t_years]
            
            # Display Final Activity
            final_activity = a0 * (0.5 ** (duration_years / half_life_years))
            st.metric(label=f"Activity at Finish Date ({end_date})", value=f"{format_num(final_activity)} Bq")
            
            # Plotting
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(t_dates, activity, label=f'{iso_name} Decay', color='blue', linewidth=2)
            
            # Half-life marker
            half_life_date = start_date + datetime.timedelta(days=(half_life_years * 365.25))
            if half_life_date <= end_date:
                 ax.axvline(x=half_life_date, color='red', linestyle='--', label=f'Half-life ({format_num(half_life_years)} y)')
                 ax.plot(half_life_date, a0/2, 'ro')

            ax.set_title(f"Radioactive Decay of {iso_name}")
            ax.set_xlabel("Date")
            ax.set_ylabel("Activity")
            
            # Format X-axis
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
            ax.xaxis.set_major_locator(mdates.AutoDateLocator())
            fig.autofmt_xdate()
            
            ax.grid(True, which='both', linestyle='--', linewidth=0.5)
            ax.legend()
            
            st.pyplot(fig)
            
            # Data table option
            with st.expander("Show Raw Data"):
                # Use a dictionary but display it more nicely in streamlit
                st.dataframe({"Date": t_dates, "Activity": activity})

if __name__ == "__main__":
    main()
