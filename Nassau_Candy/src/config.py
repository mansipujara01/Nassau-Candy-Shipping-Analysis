"""
Configuration and Master Reference Data for Nassau Candy Distributor Shipping Analysis.
Contains factory coordinates, product-to-factory mappings, state centroids, and KPI thresholds.
"""

# Factory Locations with Latitude and Longitude
FACTORIES = {
    "Lot's O' Nuts": {
        "lat": 32.881893,
        "lon": -111.768036,
        "city": "Casa Grande",
        "state": "Arizona",
        "region": "West",
        "primary_division": "Chocolate"
    },
    "Wicked Choccy's": {
        "lat": 32.076176,
        "lon": -81.088371,
        "city": "Savannah",
        "state": "Georgia",
        "region": "South",
        "primary_division": "Chocolate"
    },
    "Sugar Shack": {
        "lat": 48.119140,
        "lon": -96.181150,
        "city": "Thief River Falls",
        "state": "Minnesota",
        "region": "Midwest",
        "primary_division": "Sugar"
    },
    "Secret Factory": {
        "lat": 41.446333,
        "lon": -90.565487,
        "city": "Rock Island",
        "state": "Illinois",
        "region": "Midwest",
        "primary_division": "Mixed"
    },
    "The Other Factory": {
        "lat": 35.117500,
        "lon": -89.971107,
        "city": "Memphis",
        "state": "Tennessee",
        "region": "South",
        "primary_division": "Mixed"
    }
}

# Product-to-Factory Correlation Mapping
PRODUCT_FACTORY_MAP = {
    # Chocolate Division
    "Wonka Bar - Nutty Crunch Surprise": {
        "division": "Chocolate",
        "factory": "Lot's O' Nuts"
    },
    "Wonka Bar - Fudge Mallows": {
        "division": "Chocolate",
        "factory": "Lot's O' Nuts"
    },
    "Wonka Bar - Scrumdiddlyumptious": {
        "division": "Chocolate",
        "factory": "Lot's O' Nuts"
    },
    "Wonka Bar -Scrumdiddlyumptious": {
        "division": "Chocolate",
        "factory": "Lot's O' Nuts"
    },
    "Wonka Bar - Milk Chocolate": {
        "division": "Chocolate",
        "factory": "Wicked Choccy's"
    },
    "Wonka Bar - Triple Dazzle Caramel": {
        "division": "Chocolate",
        "factory": "Wicked Choccy's"
    },
    # Sugar Division
    "Laffy Taffy": {
        "division": "Sugar",
        "factory": "Sugar Shack"
    },
    "SweeTARTS": {
        "division": "Sugar",
        "factory": "Sugar Shack"
    },
    "Nerds": {
        "division": "Sugar",
        "factory": "Sugar Shack"
    },
    "Fun Dip": {
        "division": "Sugar",
        "factory": "Sugar Shack"
    },
    "Everlasting Gobstopper": {
        "division": "Sugar",
        "factory": "Secret Factory"
    },
    "Hair Toffee": {
        "division": "Sugar",
        "factory": "The Other Factory"
    },
    # Other Division
    "Fizzy Lifting Drinks": {
        "division": "Other",
        "factory": "Sugar Shack"
    },
    "Lickable Wallpaper": {
        "division": "Other",
        "factory": "Secret Factory"
    },
    "Wonka Gum": {
        "division": "Other",
        "factory": "Secret Factory"
    },
    "Kazookles": {
        "division": "Other",
        "factory": "The Other Factory"
    }
}

# Standard US State Centroid Coordinates for Mapping & Haversine Distance
US_STATE_COORDINATES = {
    "Alabama": {"lat": 32.806671, "lon": -86.791130, "code": "AL", "region": "South"},
    "Alaska": {"lat": 61.370716, "lon": -152.404419, "code": "AK", "region": "West"},
    "Arizona": {"lat": 33.729759, "lon": -111.431221, "code": "AZ", "region": "West"},
    "Arkansas": {"lat": 34.969704, "lon": -92.373123, "code": "AR", "region": "South"},
    "California": {"lat": 36.116203, "lon": -119.681564, "code": "CA", "region": "West"},
    "Colorado": {"lat": 39.059811, "lon": -105.311104, "code": "CO", "region": "West"},
    "Connecticut": {"lat": 41.597782, "lon": -72.755371, "code": "CT", "region": "East"},
    "Delaware": {"lat": 39.318523, "lon": -75.507141, "code": "DE", "region": "East"},
    "District of Columbia": {"lat": 38.897438, "lon": -77.026817, "code": "DC", "region": "East"},
    "Florida": {"lat": 27.766279, "lon": -81.686783, "code": "FL", "region": "South"},
    "Georgia": {"lat": 33.040619, "lon": -83.643074, "code": "GA", "region": "South"},
    "Hawaii": {"lat": 21.094318, "lon": -157.498337, "code": "HI", "region": "West"},
    "Idaho": {"lat": 44.240459, "lon": -114.478828, "code": "ID", "region": "West"},
    "Illinois": {"lat": 40.349457, "lon": -88.986137, "code": "IL", "region": "Central"},
    "Indiana": {"lat": 39.849426, "lon": -86.258278, "code": "IN", "region": "Central"},
    "Iowa": {"lat": 42.011539, "lon": -93.210526, "code": "IA", "region": "Central"},
    "Kansas": {"lat": 38.526600, "lon": -96.726486, "code": "KS", "region": "Central"},
    "Kentucky": {"lat": 37.668140, "lon": -84.670067, "code": "KY", "region": "South"},
    "Louisiana": {"lat": 31.169546, "lon": -91.867805, "code": "LA", "region": "South"},
    "Maine": {"lat": 44.693947, "lon": -69.381927, "code": "ME", "region": "East"},
    "Maryland": {"lat": 39.063946, "lon": -76.802101, "code": "MD", "region": "East"},
    "Massachusetts": {"lat": 42.230171, "lon": -71.530106, "code": "MA", "region": "East"},
    "Michigan": {"lat": 43.326618, "lon": -84.536095, "code": "MI", "region": "Central"},
    "Minnesota": {"lat": 45.694454, "lon": -93.900192, "code": "MN", "region": "Central"},
    "Mississippi": {"lat": 32.741646, "lon": -89.678696, "code": "MS", "region": "South"},
    "Missouri": {"lat": 38.456085, "lon": -92.288368, "code": "MO", "region": "Central"},
    "Montana": {"lat": 46.921925, "lon": -110.454353, "code": "MT", "region": "West"},
    "Nebraska": {"lat": 41.125370, "lon": -98.268082, "code": "NE", "region": "Central"},
    "Nevada": {"lat": 38.313515, "lon": -117.055374, "code": "NV", "region": "West"},
    "New Hampshire": {"lat": 43.452492, "lon": -71.563896, "code": "NH", "region": "East"},
    "New Jersey": {"lat": 40.298904, "lon": -74.521011, "code": "NJ", "region": "East"},
    "New Mexico": {"lat": 34.840515, "lon": -106.248482, "code": "NM", "region": "West"},
    "New York": {"lat": 42.165726, "lon": -74.948051, "code": "NY", "region": "East"},
    "North Carolina": {"lat": 35.630066, "lon": -79.806419, "code": "NC", "region": "South"},
    "North Dakota": {"lat": 47.528912, "lon": -99.784012, "code": "ND", "region": "Central"},
    "Ohio": {"lat": 40.388783, "lon": -82.764915, "code": "OH", "region": "East"},
    "Oklahoma": {"lat": 35.565342, "lon": -96.928917, "code": "OK", "region": "South"},
    "Oregon": {"lat": 44.572021, "lon": -122.070938, "code": "OR", "region": "West"},
    "Pennsylvania": {"lat": 40.590752, "lon": -77.209755, "code": "PA", "region": "East"},
    "Rhode Island": {"lat": 41.680893, "lon": -71.511780, "code": "RI", "region": "East"},
    "South Carolina": {"lat": 33.856892, "lon": -80.945007, "code": "SC", "region": "South"},
    "South Dakota": {"lat": 44.299782, "lon": -99.438828, "code": "SD", "region": "Central"},
    "Tennessee": {"lat": 35.747845, "lon": -86.692345, "code": "TN", "region": "South"},
    "Texas": {"lat": 31.054487, "lon": -97.563461, "code": "TX", "region": "South"},
    "Utah": {"lat": 40.150032, "lon": -111.862434, "code": "UT", "region": "West"},
    "Vermont": {"lat": 44.045876, "lon": -72.710686, "code": "VT", "region": "East"},
    "Virginia": {"lat": 37.769337, "lon": -78.169968, "code": "VA", "region": "South"},
    "Washington": {"lat": 47.400902, "lon": -121.490494, "code": "WA", "region": "West"},
    "West Virginia": {"lat": 38.491226, "lon": -80.954453, "code": "WV", "region": "East"},
    "Wisconsin": {"lat": 44.268543, "lon": -89.616508, "code": "WI", "region": "Central"},
    "Wyoming": {"lat": 42.755966, "lon": -107.302490, "code": "WY", "region": "West"},
    # Canadian Provinces
    "Ontario": {"lat": 51.2538, "lon": -85.3232, "code": "ON", "region": "Canada"},
    "British Columbia": {"lat": 53.7267, "lon": -127.6476, "code": "BC", "region": "Canada"},
    "Alberta": {"lat": 53.9333, "lon": -116.5765, "code": "AB", "region": "Canada"},
    "Quebec": {"lat": 52.9399, "lon": -73.5491, "code": "QC", "region": "Canada"},
    "Manitoba": {"lat": 53.7609, "lon": -98.8139, "code": "MB", "region": "Canada"},
    "Saskatchewan": {"lat": 52.9399, "lon": -106.4509, "code": "SK", "region": "Canada"},
    "Nova Scotia": {"lat": 44.6820, "lon": -63.7443, "code": "NS", "region": "Canada"},
    "New Brunswick": {"lat": 46.5653, "lon": -66.4619, "code": "NB", "region": "Canada"},
    "Newfoundland and Labrador": {"lat": 53.1355, "lon": -57.6604, "code": "NL", "region": "Canada"},
    "Prince Edward Island": {"lat": 46.5107, "lon": -63.4168, "code": "PE", "region": "Canada"}
}

# SLA Benchmarks by Ship Mode (Target Lead Time in Days)
SHIP_MODE_SLA = {
    "Same Day": 1,
    "First Class": 2,
    "Second Class": 4,
    "Standard Class": 6
}

# Theme Color Palettes (Navy, Cyan, Orange Professional Logistics Theme)
COLORS = {
    "primary": "#0A2540",
    "secondary": "#00D4B2",
    "accent_blue": "#00A3FF",
    "accent_orange": "#FF8C42",
    "accent_red": "#FF4D4D",
    "accent_green": "#00E676",
    "accent_yellow": "#FFD166",
    "card_bg": "#102A45",
    "card_border": "#1E3D5F",
    "background": "#071626",
    "text": "#E8F0F8",
    "text_muted": "#8EA6C1"
}

# Factory Signature Colors for Geospatial and Charts
FACTORY_COLORS = {
    "Lot's O' Nuts": "#FF8C42",       # Warm Orange
    "Wicked Choccy's": "#00D4B2",     # Bright Teal
    "Sugar Shack": "#00A3FF",         # Ocean Blue
    "Secret Factory": "#FF4D4D",      # Coral Red
    "The Other Factory": "#FFD166"    # Gold Amber
}

# Ship Mode Colors
SHIP_MODE_COLORS = {
    "Standard Class": "#00A3FF",
    "Second Class": "#00D4B2",
    "First Class": "#FFD166",
    "Same Day": "#FF8C42"
}

