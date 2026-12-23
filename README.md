# Smart Nutrition Advisor – Version 3

Four-page Streamlit academic prototype:
1. Personal Dashboard
2. Food Nutrition Explorer
3. Smart Meal Planner
4. Personalized Hydration Center

Hydration Center includes optional user-entered reference amount, water logging, up to four configurable in-app reminder times, daily entries and a chart.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Render
Build: `pip install -r requirements.txt`
Start: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

## Important
The application does not calculate an individual's water requirement from height and weight. A reference amount should only be entered when advised by an appropriate healthcare professional or caregiver. For users under 18, the app does not calculate a target. Reminder prompts are in-app only while the app is open; true background push notifications require a separate notification service and permission. Logs/settings are session-only in this prototype. Nutrition values are illustrative estimates.
