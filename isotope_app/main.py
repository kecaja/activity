#!/usr/bin/env python3
import json
import math
import sys
import re
import difflib
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import datetime

import os

# Get the directory where the script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_FILE = os.path.join(SCRIPT_DIR, 'isotopes.json')

def load_database():
    try:
        with open(DATABASE_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {DATABASE_FILE} not found. Please run generate_data.py first.")
        sys.exit(1)

def normalize_input(user_input):
    """
    Tries to normalize user input to 'Element-Mass' format.
    Examples:
    'c14' -> 'C-14'
    'c-14' -> 'C-14'
    'Carbon-14' -> 'C-14' (Requires element name mapping, skipping for now, assuming symbol)
    'u 235' -> 'U-235'
    """
    # Remove spaces
    clean = user_input.strip().replace(" ", "").upper()
    
    # regex match: Letters followed by Numbers
    match = re.match(r"^([A-Z]+)-?(\d+)$", clean)
    if match:
        element = match.group(1).title() # C, U, Co
        mass = match.group(2)
        return f"{element}-{mass}"
    
    return user_input # Return original if no standard pattern matched

def find_isotope(user_input, db):
    normalized = normalize_input(user_input)
    
    # 1. Exact match (normalized)
    if normalized in db:
        return normalized, db[normalized]
    
    # 2. Case-insensitive exact search in keys
    for key in db:
        if key.lower() == user_input.lower().replace(" ", "").replace("-", ""):
            return key, db[key]

    # 3. Fuzzy match
    keys = list(db.keys())
    # close_matches = difflib.get_close_matches(normalized, keys, n=5, cutoff=0.6)
    # Better fuzzy matching often considers substring or simple similarity
    
    # Let's try to match purely on string similarity if normalized failed completely
    close_matches = difflib.get_close_matches(user_input, keys, n=5, cutoff=0.5)
    
    if close_matches:
        print(f"Did you mean one of these? {', '.join(close_matches)}")
    
    return None, None

def get_float_input(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a number.")

def get_date_input(prompt):
    while True:
        date_str = input(prompt).strip()
        try:
            return datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2023-01-01).")

def get_date_range():
    print("--- Date Selection ---")
    start_date = get_date_input("Enter Start Date (YYYY-MM-DD): ")
    end_date = get_date_input("Enter Finish Date (YYYY-MM-DD): ")
    return start_date, end_date

def main():
    print("--- Radioactive Isotope Decay Visualizer ---")
    db = load_database()
    
    while True:
        iso_input = input("\nEnter Isotope Name (e.g., C-14, U-235) [or 'q' to quit]: ").strip()
        if iso_input.lower() == 'q':
            break
            
        name, half_life_years = find_isotope(iso_input, db)
        
        if name:
            print(f"Found: {name}")
            print(f"Half-life: {half_life_years:.4e} years")
            
            a0 = get_float_input(f"Enter Initial Activity for {name} (arbitrary units, e.g., Bq): ")
            
            start_date, end_date = get_date_range()
            
            if start_date is None or end_date is None:
                print("Date selection cancelled.")
                continue
                
            if end_date <= start_date:
                print("Error: Finish date must be after Start date.")
                continue
                
            print(f"Time Range: {start_date} to {end_date}")
            
            # Calculate duration
            delta_days = (end_date - start_date).days
            duration_years = delta_days / 365.25
            
            # Calculation
            # Time points (0 to duration in years)
            t_years = np.linspace(0, duration_years, 500)
            
            # Calculate Activity
            # A(t) = A0 * (1/2)^(t / T_half)
            activity = a0 * (0.5 ** (t_years / half_life_years))
            
            # Convert t_years back to dates for plotting
            # We add days corresponding to t_years to start_date
            t_dates = [start_date + datetime.timedelta(days=(y * 365.25)) for y in t_years]
            
            # Plotting
            plt.figure(figsize=(10, 6))
            plt.plot(t_dates, activity, label=f'{name} Decay', color='blue', linewidth=2)
            
            # Add half-life marker logic is a bit complex with dates, let's keep it simple for now
            # If the half-life falls within the range, we can plot it.
            half_life_date = start_date + datetime.timedelta(days=(half_life_years * 365.25))
            
            # Compare dates (datetime.date vs datetime.date)
            # t_dates[-1] is the end date
            if half_life_date <= end_date:
                 plt.axvline(x=half_life_date, color='red', linestyle='--', label=f'Half-life ({half_life_years:.2e} y)')
                 plt.plot(half_life_date, a0/2, 'ro') # point at half life

            plt.title(f"Radioactive Decay of {name}")
            plt.xlabel("Date")
            plt.ylabel("Activity")
            
            # Format X-axis as dates
            plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
            plt.gca().xaxis.set_major_locator(mdates.AutoDateLocator())
            plt.gcf().autofmt_xdate() # Rotate labels if needed
            
            plt.grid(True, which='both', linestyle='--', linewidth=0.5)
            plt.legend()
            
            output_file = f"{name}_decay.png"
            plt.savefig(output_file)
            print(f"Plot saved to {output_file}")
            print("Attempting to show plot window...")
            try:
                plt.show()
            except Exception as e:
                print(f"Could not open plot window (running in headless environment?): {e}")

        else:
            print(f"Isotope '{iso_input}' not found in database.")

if __name__ == "__main__":
    main()
