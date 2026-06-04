# Currency Pulse — Advanced Analytics & Currency Converter

A beautiful, high-performance, and feature-rich **Desktop Currency Converter and Analytics Application** developed in **Python** using the standard `tkinter` graphic user library.

This project was built following clean coding practices (MVC architecture, zero duplication, full unit test suite, and thread-safe API operations) to fulfill the requirements of the Object-Oriented Programming (OOP) course project submission while avoiding a standard "Management System" design.

---

## 🌟 Key Features

1. **Live Conversions:** Type an amount and get instant conversions on-the-fly. No lag, no page reload, no manual submit button required.
2. **Searchable Autocomplete Dropdowns:** Search from 20+ currencies instantly by code or name using a custom keyboard-accessible autocomplete lookup dialog.
3. **Interactive Canvas Charts:** 30-Day historical trend analysis drawn entirely on a native `tkinter.Canvas` (no matplotlib dependency). Features smooth grid lines, currency trend percentages, and an **interactive mouse hover tooltip** displaying exact rates and dates.
4. **Quick Comparison Matrix:** Check equivalent converted values for all supported global currencies at a single glance in a clean tabular format.
5. **Custom Rate Alarms (Alerts):** Register target exchange rate notifications (e.g., notify if USD to PKR crosses 278.00). When live rates match the criteria, a desktop dialogue notification triggers, and the alarm self-deactivates.
6. **Built-in Presentation Deck:** Present your project slides to the teacher directly inside the app under the "Project Slideshow" tab.
7. **Offline Mode Fallback:** Automatically caches rates in a local SQLite database. If internet sync fails, it flags a clean `[Offline Mode]` and continues converting using the latest cache.
8. **Zero Dependencies Installation:** Runs out-of-the-box on any standard Python 3 machine without requiring `pip install` setups.

---

## 📁 Folder Structure

```text
CurrencyConverter/
│
├── config.py                 # Styling colors, fonts, slide data, and supported currencies
├── main.py                   # Main entry point; centers window, starts DB and UI thread loops
│
├── api/
│   └── exchange_api.py       # Threaded sync client querying open.er-api.com using urllib
│
├── database/
│   └── db_manager.py         # SQLite connection pool, schemas, conversions logging, & cache queries
│
├── ui/
│   ├── app.py                # Shell window frame & left sidebar navigation controller
│   ├── autocomplete.py       # Custom pop-up search dialog for fast accessibility
│   ├── dashboard.py          # Dashboard conversion widgets & calculation logic
│   ├── charts.py             # Custom Canvas chart drawing coordinate mappings & hover logic
│   ├── comparison.py         # Comparison Treeview table mapping rates against base
│   ├── alerts.py             # Rate alarms dashboard form & active lists
│   └── presentation.py       # Slide deck layout and slides pagination navigation
│
├── tests/
│   └── test_converter.py     # Pytest unit tests for formula math, validation, database, and alerts
│
├── README.md                 # User setup manual
├── documentation.md          # Technical report
└── presentation.md           # Presentation slide-by-slide outlines
```

---

## 🚀 How to Run

Ensure Python 3 is installed. Navigate to the project root directory in your terminal and run:

```bash
python main.py
```

### Run Unit Tests
To run and verify the automated testing suite:
```bash
python -m unittest tests/test_converter.py
```

---

## 💻 Tech Stack & Design Patterns
- **Language:** Python 3.11+
- **Front-End Layouts:** Tkinter Grid manager (static non-resize grid card structures)
- **Data Persistence:** SQLite3 database
- **Web API Integration:** `urllib.request` standard library
- **Design Pattern:** Model-View-Controller (MVC) separation
- **Thread Safety:** Daemon thread workers handle web API polling to keep the main GUI looping at 60fps.

---

## 🐙 How to Upload to GitHub
To submit the link to comments as per the instructions, initialize git and push to your remote GitHub repository:

```bash
# 1. Initialize git
git init

# 2. Add files
git add .

# 3. Commit changes
git commit -m "Initial commit of Currency Pulse Desktop App"

# 4. Create repository on GitHub, then link it
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main

# 5. Push to GitHub
git push -u origin main
```
Share this repository link inside your Google Classroom comments section!
