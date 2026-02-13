import pandas as pd
import folium
from folium.plugins import MarkerCluster
import random
import time
import requests
import webbrowser
from datetime import datetime

# --- CONFIG ---
CSV_FILE = "data/threats.csv"        # initial threat CSV
MAP_FILE = "maps/threat_map.html"    # output HTML
UPDATE_INTERVAL = 5                   # seconds

# --- HELPER FUNCTION ---
def get_coordinates(ip):
    """
    Get real-world coordinates for an IP using ip-api.com.
    If API fails, returns random coordinates.
    """
    try:
        res = requests.get(f"http://ip-api.com/json/{ip}").json()
        lat = res.get("lat")
        lon = res.get("lon")
        if lat is not None and lon is not None:
            return lat, lon
        else:
            raise ValueError
    except:
        return random.uniform(-60, 70), random.uniform(-180, 180)

# --- LOAD INITIAL DATA ---
df = pd.read_csv(CSV_FILE)

# --- FIX: Split coordinates into separate columns ---
coords = df['IP'].apply(lambda x: get_coordinates(x))
df['Latitude'] = coords.apply(lambda x: x[0])
df['Longitude'] = coords.apply(lambda x: x[1])

# --- INITIALIZE MAP ---
m = folium.Map(location=[20,0], zoom_start=2)
marker_cluster = MarkerCluster().add_to(m)

# --- FUNCTION TO ADD MARKER ---
def add_threat(row):
    color_map = {"High":"red", "Medium":"orange", "Low":"green"}
    color = color_map.get(row['Severity'], "blue")

    # Risk score
    risk_score = {"High": random.randint(80,100),
                  "Medium": random.randint(40,79),
                  "Low": random.randint(1,39)}.get(row['Severity'], 50)

    # Attack time
    attack_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    popup_text = (
        f"IP: {row['IP']}<br>"
        f"Type: {row['ThreatType']}<br>"
        f"Severity: {row['Severity']}<br>"
        f"Risk Score: {risk_score}<br>"
        f"Time: {attack_time}"
    )

    folium.CircleMarker(
        location=[row['Latitude'], row['Longitude']],
        radius=8 + (1 if row['Severity']=="High" else 0),
        popup=popup_text,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.7
    ).add_to(marker_cluster)

# --- ADD INITIAL THREATS ---
for idx, row in df.iterrows():
    add_threat(row)

# Save initial map
m.save(MAP_FILE)
print(f"Initial map ready: {MAP_FILE}")

# Auto open browser
webbrowser.open(MAP_FILE)

# --- REAL-TIME SIMULATION ---
while True:
    time.sleep(UPDATE_INTERVAL)

    # Generate new threat
    new_ip = f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}"
    new_type = random.choice(["Malware","Phishing","Ransomware","BruteForce","Spyware"])
    new_severity = random.choices(["High","Medium","Low"], weights=[0.3,0.4,0.3])[0]

    # Get coordinates
    lat, lon = get_coordinates(new_ip)

    new_row = pd.DataFrame([{
        "IP": new_ip,
        "ThreatType": new_type,
        "Severity": new_severity,
        "Latitude": lat,
        "Longitude": lon
    }])

    # Append to dataframe
    df = pd.concat([df, new_row], ignore_index=True)

    # Add to map
    add_threat(new_row.iloc[0])
    m.save(MAP_FILE)
    print(f"New threat added: {new_ip} | {new_type} | {new_severity}")