# FlatBuddy — Property Rental & Flatmate Discovery Platform

> *"Your New City. Your New Home. Your New Buddy."*

FlatBuddy is a full-stack **Python + Django + Bootstrap 5** property rental and two-way flatmate discovery platform built for Indore, Madhya Pradesh (and architected to scale across Indian cities).

## Key Features
- **Single Multi-Role Account System:** Search flats, post flatmate requirements, and list properties from one account.
- **Find Flats Module:** Filter by city, locality, property type, rent range, BHK, bathrooms, furnishing, and sorting. Private addresses stay hidden.
- **Two-Way Flatmate Marketplace:**
  - *Post Type A:* Need a Roommate (already have a flat/room)
  - *Post Type B:* Need a Room (looking for accommodation/flatmate)
- **Listing Views & No-Graph Analytics:** 30-minute deduplicated view tracking (excludes owner views, supports anonymous & logged-in users) with clean numerical stat cards and ranked tables.
- **Real-Time Chat:** Django Channels + WebSockets (with automatic HTTP fallback for simple local demos).
- **Rule-Based Buddy Assistant:** Floating free assistant widget for navigation, posting help, and safety tips.
- **User & Custom Admin Dashboards:** Manage listings, requests, enquiries, favorites, notifications, reports, and moderation—strictly without charts or graphs.

## Quick Start (Windows / macOS / Linux)

1. **Extract the ZIP** and open a terminal inside the project folder.
2. **Create & activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run migrations & load Indore sample data:**
   ```bash
   python manage.py makemigrations accounts properties flatmates interactions chat
   python manage.py migrate
   python manage.py seed_flatbuddy
   ```
5. **Start the server:**
   ```bash
   python manage.py runserver
   ```
6. Open `http://127.0.0.1:8000/` in your browser.

### Demo Login Accounts (Created by `seed_flatbuddy`)
- **Admin:** `admin` / `admin123` (Access `/admin/` and `/admin-dashboard/`)
- **Demo User (Mani):** `mani` / `demo1234`
- **Property Owner (Rohit):** `rohit` / `demo1234`
- **Student (Akash):** `akash` / `demo1234`
- **Professional (Priya):** `priya` / `demo1234`

## Switching to PostgreSQL & Redis (Production)
Copy `.env.example` to `.env`, set `USE_POSTGRES=True` and `USE_REDIS=True`, fill in your PostgreSQL credentials, and run `python manage.py migrate`.
