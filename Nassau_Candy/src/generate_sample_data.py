"""
Synthetic Dataset Generator for Nassau Candy Distributor Shipping Route Efficiency Analysis.
Generates realistic order, customer, product, and shipment data strictly adhering to
the project dataset schema, product-to-factory correlations, and operational dynamics.
"""

import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from .config import FACTORIES, PRODUCT_FACTORY_MAP, US_STATE_COORDINATES

# Realistic US Major Cities mapped to States
STATE_CITIES = {
    "Alabama": ["Birmingham", "Montgomery", "Mobile", "Huntsville"],
    "Arizona": ["Phoenix", "Tucson", "Mesa", "Scottsdale", "Chandler"],
    "Arkansas": ["Little Rock", "Fort Smith", "Fayetteville", "Springdale"],
    "California": ["Los Angeles", "San Francisco", "San Diego", "San Jose", "Sacramento", "Fresno"],
    "Colorado": ["Denver", "Colorado Springs", "Aurora", "Fort Collins"],
    "Connecticut": ["Bridgeport", "New Haven", "Stamford", "Hartford"],
    "Delaware": ["Wilmington", "Dover", "Newark"],
    "Florida": ["Miami", "Orlando", "Tampa", "Jacksonville", "Tallahassee", "Fort Lauderdale"],
    "Georgia": ["Atlanta", "Savannah", "Augusta", "Columbus", "Macon"],
    "Idaho": ["Boise", "Meridian", "Nampa", "Idaho Falls"],
    "Illinois": ["Chicago", "Aurora", "Naperville", "Rockford", "Peoria"],
    "Indiana": ["Indianapolis", "Fort Wayne", "Evansville", "South Bend"],
    "Iowa": ["Des Moines", "Cedar Rapids", "Davenport", "Sioux City"],
    "Kansas": ["Wichita", "Overland Park", "Kansas City", "Topeka"],
    "Kentucky": ["Louisville", "Lexington", "Bowling Green", "Owensboro"],
    "Louisiana": ["New Orleans", "Baton Rouge", "Shreveport", "Lafayette"],
    "Maine": ["Portland", "Lewiston", "Bangor", "South Portland"],
    "Maryland": ["Baltimore", "Frederick", "Rockville", "Gaithersburg"],
    "Massachusetts": ["Boston", "Worcester", "Springfield", "Cambridge"],
    "Michigan": ["Detroit", "Grand Rapids", "Warren", "Sterling Heights", "Ann Arbor"],
    "Minnesota": ["Minneapolis", "Saint Paul", "Rochester", "Duluth", "Bloomington"],
    "Mississippi": ["Jackson", "Gulfport", "Southaven", "Biloxi"],
    "Missouri": ["Kansas City", "Saint Louis", "Springfield", "Columbia"],
    "Montana": ["Billings", "Missoula", "Great Falls", "Bozeman"],
    "Nebraska": ["Omaha", "Lincoln", "Bellevue", "Grand Island"],
    "Nevada": ["Las Vegas", "Henderson", "Reno", "North Las Vegas"],
    "New Hampshire": ["Manchester", "Nashua", "Concord", "Dover"],
    "New Jersey": ["Newark", "Jersey City", "Paterson", "Elizabeth", "Trenton"],
    "New Mexico": ["Albuquerque", "Las Cruces", "Rio Rancho", "Santa Fe"],
    "New York": ["New York City", "Buffalo", "Rochester", "Yonkers", "Syracuse", "Albany"],
    "North Carolina": ["Charlotte", "Raleigh", "Greensboro", "Durham", "Winston-Salem"],
    "North Dakota": ["Fargo", "Bismarck", "Grand Forks", "Minot"],
    "Ohio": ["Columbus", "Cleveland", "Cincinnati", "Toledo", "Akron"],
    "Oklahoma": ["Oklahoma City", "Tulsa", "Norman", "Broken Arrow"],
    "Oregon": ["Portland", "Salem", "Eugene", "Gresham", "Hillsboro"],
    "Pennsylvania": ["Philadelphia", "Pittsburgh", "Allentown", "Reading", "Erie"],
    "Rhode Island": ["Providence", "Warwick", "Cranston", "Pawtucket"],
    "South Carolina": ["Charleston", "Columbia", "North Charleston", "Mount Pleasant"],
    "South Dakota": ["Sioux Falls", "Rapid City", "Aberdeen"],
    "Tennessee": ["Nashville", "Memphis", "Knoxville", "Chattanooga", "Clarksville"],
    "Texas": ["Houston", "San Antonio", "Dallas", "Austin", "Fort Worth", "El Paso"],
    "Utah": ["Salt Lake City", "West Valley City", "Provo", "West Jordan"],
    "Vermont": ["Burlington", "South Burlington", "Rutland"],
    "Virginia": ["Virginia Beach", "Norfolk", "Chesapeake", "Richmond", "Alexandria"],
    "Washington": ["Seattle", "Spokane", "Tacoma", "Vancouver", "Bellevue"],
    "West Virginia": ["Charleston", "Huntington", "Morgantown", "Parkersburg"],
    "Wisconsin": ["Milwaukee", "Madison", "Green Bay", "Kenosha"],
    "Wyoming": ["Cheyenne", "Casper", "Laramie"]
}

SHIP_MODES = [
    ("Standard Class", 0.60),
    ("Second Class", 0.20),
    ("First Class", 0.15),
    ("Same Day", 0.05)
]

PRODUCTS = list(PRODUCT_FACTORY_MAP.keys())


def generate_nassau_dataset(num_records: int = 5000, seed: int = 42) -> pd.DataFrame:
    """
    Generates a synthetic order dataset matching the Nassau Candy distribution requirements.
    """
    random.seed(seed)
    np.random.seed(seed)
    
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2025, 12, 31)
    date_range_days = (end_date - start_date).days
    
    states = list(US_STATE_COORDINATES.keys())
    # State population-based weights approximation for realism
    top_pop_states = ["California", "Texas", "Florida", "New York", "Pennsylvania", "Illinois", "Ohio", "Georgia", "North Carolina", "Michigan"]
    state_weights = [4 if s in top_pop_states else 1 for s in states]
    state_weights = [w / sum(state_weights) for w in state_weights]
    
    ship_mode_names = [m[0] for m in SHIP_MODES]
    ship_mode_probs = [m[1] for m in SHIP_MODES]
    
    # Generate 500 unique customer pools
    customers = [f"CUST-{1000 + i}" for i in range(500)]
    
    rows = []
    for row_id in range(1, num_records + 1):
        order_num = 100000 + (row_id % 3500)
        order_id = f"CA-202{random.choice([3, 4, 5])}-{order_num}"
        customer_id = random.choice(customers)
        
        # Random order date
        order_dt = start_date + timedelta(days=random.randint(0, date_range_days))
        
        # Product and mapped division & factory
        product_name = random.choice(PRODUCTS)
        division = PRODUCT_FACTORY_MAP[product_name]["division"]
        factory = PRODUCT_FACTORY_MAP[product_name]["factory"]
        product_id = f"PROD-{division[:3].upper()}-{1000 + PRODUCTS.index(product_name)}"
        
        # Destination geography
        state = random.choices(states, weights=state_weights, k=1)[0]
        region = US_STATE_COORDINATES[state]["region"]
        city = random.choice(STATE_CITIES.get(state, ["Metro City"]))
        postal_code = f"{random.randint(10000, 99999)}"
        
        # Ship mode
        ship_mode = random.choices(ship_mode_names, weights=ship_mode_probs, k=1)[0]
        
        # Calculate realistic lead time with operational variance & bottleneck injection
        # Base days by mode:
        if ship_mode == "Same Day":
            lead_time = 0 if random.random() < 0.70 else 1
            if random.random() < 0.05: # Rare delay
                lead_time += random.randint(1, 2)
        elif ship_mode == "First Class":
            lead_time = random.choices([1, 2, 3], weights=[0.45, 0.45, 0.10], k=1)[0]
            if random.random() < 0.12: # Delay
                lead_time += random.randint(1, 3)
        elif ship_mode == "Second Class":
            lead_time = random.choices([2, 3, 4, 5], weights=[0.20, 0.50, 0.20, 0.10], k=1)[0]
            if random.random() < 0.18: # Delay
                lead_time += random.randint(2, 4)
        else: # Standard Class
            lead_time = random.choices([3, 4, 5, 6, 7], weights=[0.15, 0.35, 0.30, 0.15, 0.05], k=1)[0]
            if random.random() < 0.22: # Delay
                lead_time += random.randint(2, 5)
                
        # Factory-specific bottleneck simulation:
        # 1. Sugar Shack (Northern Minnesota) shipping to distant Southeast/West states has higher variance due to winter weather/distance
        if factory == "Sugar Shack" and state in ["Florida", "California", "Texas", "Arizona"]:
            if random.random() < 0.35:
                lead_time += random.randint(2, 4)
                
        # 2. Lot's O' Nuts (Arizona) shipping to Northeast (Maine, Vermont, New York) cross-country bottleneck
        if factory == "Lot's O' Nuts" and state in ["Maine", "Vermont", "New Hampshire", "Massachusetts"]:
            if random.random() < 0.30:
                lead_time += random.randint(2, 5)
                
        # 3. Peak holiday season surge (November-December)
        if order_dt.month in [11, 12]:
            if random.random() < 0.25:
                lead_time += random.randint(1, 3)
                
        ship_dt = order_dt + timedelta(days=lead_time)
        
        # Financials
        units = random.randint(1, 40)
        unit_price = round(random.uniform(5.50, 65.00), 2)
        sales = round(units * unit_price, 2)
        
        # Cost and profit
        margin_pct = random.uniform(0.18, 0.45)
        cost = round(sales * (1.0 - margin_pct), 2)
        gross_profit = round(sales - cost, 2)
        
        rows.append({
            "Row ID": row_id,
            "Order ID": order_id,
            "Order Date": order_dt.strftime("%Y-%m-%d"),
            "Ship Date": ship_dt.strftime("%Y-%m-%d"),
            "Ship Mode": ship_mode,
            "Customer ID": customer_id,
            "Country/Region": "United States",
            "City": city,
            "State/Province": state,
            "Postal Code": postal_code,
            "Division": division,
            "Region": region,
            "Product ID": product_id,
            "Product Name": product_name,
            "Sales": sales,
            "Units": units,
            "Gross Profit": gross_profit,
            "Cost": cost
        })
        
    return pd.DataFrame(rows)


if __name__ == "__main__":
    output_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_csv = os.path.join(output_dir, "nassau_candy_orders.csv")
    print(f"Generating synthetic dataset with 6,000 orders to {target_csv}...")
    df = generate_nassau_dataset(6000)
    df.to_csv(target_csv, index=False)
    print("Done! Generated dataset successfully.")
