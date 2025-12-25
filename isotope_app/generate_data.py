import json
from mendeleev import element

# Constants
SEC_IN_YEAR = 365.25 * 24 * 3600

# Conversion to YEARS
UNIT_MAP = {
    # Years and multiples
    'year': 1.0,
    'kyear': 1e3,
    'Myear': 1e6,
    'Gyear': 1e9,
    'Tyear': 1e12,
    'Pyear': 1e15,
    'Eyear': 1e18,
    'Zyear': 1e21,
    'Yyear': 1e24,
    
    # Common time units
    'day': 1.0 / 365.25,
    'hour': 1.0 / (365.25 * 24),
    'minute': 1.0 / (365.25 * 24 * 60),
    'sec': 1.0 / SEC_IN_YEAR,
    
    # Sub-seconds (convert to seconds then to years)
    'msec': 1e-3 / SEC_IN_YEAR,
    'usec': 1e-6 / SEC_IN_YEAR,
    'nsec': 1e-9 / SEC_IN_YEAR,
    'psec': 1e-12 / SEC_IN_YEAR,
    'asec': 1e-18 / SEC_IN_YEAR, # atto
    'zsec': 1e-21 / SEC_IN_YEAR, # zepto
    'ysec': 1e-24 / SEC_IN_YEAR, # yocto
}

def generate_isotope_db():
    database = {}
    
    # Iterate through elements 1 to 118
    for atomic_num in range(1, 119):
        try:
            el = element(atomic_num)
            symbol = el.symbol
            
            for iso in el.isotopes:
                if iso.half_life is None or iso.half_life_unit is None:
                    continue
                
                unit = iso.half_life_unit
                value = iso.half_life
                
                if unit not in UNIT_MAP:
                    print(f"Skipping {symbol}-{iso.mass_number}: Unknown unit '{unit}'")
                    continue
                
                half_life_years = value * UNIT_MAP[unit]
                
                # key: "Symbol-MassNumber" (e.g., C-14)
                key = f"{symbol}-{iso.mass_number}"
                
                # Check for duplicates? Usually unique by mass number for an element.
                # However, mendeleev might list isomers (m, m1).
                # iso.mass_number is integer.
                # If we want to distinguish isomers (e.g. Tc-99 vs Tc-99m), we need to check isomer data.
                # mendeleev has 'isomer' attribute?
                # Let's check attributes from previous probe: 'is_radioactive', 'is_stable', ... no obvious 'isomer' flag in the dir() list.
                # But 'abundance' might separate them.
                # For simplicity in this 'simple' CLI, we will overwrite or just take the ground state if possible.
                # Often the main isotope is listed first or we can just key by mass number.
                # If multiple exist for same mass number, we might just store the last one or try to pick the longest lived?
                # Let's simple key by Symbol-MassNumber.
                
                database[key] = half_life_years
                
        except Exception as e:
            print(f"Error processing element {atomic_num}: {e}")

    with open('isotopes.json', 'w') as f:
        json.dump(database, f, indent=4)
    
    print(f"Generated database with {len(database)} isotopes.")

if __name__ == "__main__":
    generate_isotope_db()
