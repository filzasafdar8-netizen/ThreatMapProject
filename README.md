Real-Time Threat Map
This project simulates a mini SOC dashboard with real-time threat visualization on a world map.  

### Features
- Real-time threat simulation every 5 seconds
- Real IP geolocation using `ip-api.com`
- Severity and risk score color-coded
- Attack time displayed
- Browser auto-opens map

### How to Run
1. Create virtual environment and activate:
python -m venv venv venv\Scripts\activate
2. Install required packages:
pip install pandas folium requests

3. Run main script:
python main.py