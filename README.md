# AutoCare AI
## Setup
    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    mysql -u root -p -e "CREATE DATABASE autocare_ai CHARACTER SET utf8mb4;"
    cp .env.example .env            # Windows: copy .env.example .env ; then edit it
    python scripts/init_db.py
    python scripts/seed_data.py     # creates your admin account and demo packages
    python app.py                   # http://127.0.0.1:5000
    python -m pytest                # tests use in-memory SQLite

Demo prices are placeholders.

## Phases
1. Done: app factory, 10 database models, registration, login, logout, dashboard counts.
2. Vehicles, service history, profile, forgot password, sidebar.
3. Packages, slots, transactional booking, tracking, notifications.
4. Admin interface and Plotly charts.
5. AI engine (rules plus decision tree, synthetic data).
6. Scrum documents and viva outline.
