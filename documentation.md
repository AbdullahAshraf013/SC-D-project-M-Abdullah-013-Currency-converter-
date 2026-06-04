# Currency Pulse Desktop Dashboard — Project Documentation Report

**Course Project Submission**  
**Technology:** Python 3, Tkinter Desktop GUI, SQLite3 Database  

---

## 1. Introduction & Abstract
In global financial systems, currency exchange rate tracking and analytics are crucial for developers, businesses, and traders. While many legacy coursework submissions focus on standard "Management Systems" (which are often repetitious CRUD implementations), this project introduces **Currency Pulse**—a desktop analytical dashboard built with Object-Oriented Python and Tkinter. 

Currency Pulse allows real-time exchange rates queries, manages cached calculations for offline failover, tracks user transactional history, maintains custom target threshold alarms, and draws beautiful trend analytics. It requires zero third-party dependencies, making it simple to deploy and grade.

## 2. Project Objectives
- **Modern User Experience (UX):** Replacing outdated default Tkinter combobox lists with a custom-engineered search-as-you-type modal.
- **Offline Integrity:** Restoring exchange capabilities via local SQLite caches when a machine experiences network outage.
- **Interactive Visual Graphics:** Constructing custom analytics charts utilizing mathematical mapping on Canvas to render gradient area fills and hover tooltips.
- **Robust Exception Handling:** Protecting calculations and runtime threads against malformed network responses, API timeouts, invalid amount inputs, and database locks.
- **Clean Object-Oriented Code:** Standardizing on MVC design, inheritance structures, and Single Responsibility principles.

---

## 3. Technology Stack & Tools
- **Runtime Environment:** Python 3.11+
- **Graphical Interface Framework:** Standard `tkinter` & `tkinter.ttk` (Clam engine theme)
- **Database Engine:** `sqlite3` (built-in relational SQL database)
- **Networking Utility:** `urllib.request` and `json` parsing
- **Testing Engine:** Python standard library `unittest` framework
- **Development Tooling:** Windows powershell shell execution

---

## 4. Software Architecture & OOP Principles

This application adopts the **Model-View-Controller (MVC)** layout:
- **Model (Data Layer):** Managed by `database/db_manager.py` (caching, logging, configuration state).
- **View (UI Layer):** Divided into distinct class frames under `ui/` (`dashboard.py`, `charts.py`, etc.) inheriting from `tk.Frame`.
- **Controller (Coordination Layer):** Run by `ui/app.py` (coordinates frame swaps, delegates thread calls, handles global event bindings).

### Core OOP Principles Applied:
1. **Inheritance:** Every view frame (e.g., `DashboardFrame`, `ChartsFrame`) inherits from `tk.Frame`, extending standard frame behaviors with customized visual drawing and calculation hooks.
2. **Encapsulation:** Class states (e.g., `self.exchange_rates`, active dropdown targets, coordinates cache) are protected inside their respective frames, exposed only through safe public handler callbacks.
3. **Polymorphism:** Views implement standard refresh hooks (e.g. `refresh_matrix`, `refresh_alerts_list`) allowing the parent controller `switch_tab()` to invoke customized refresh behaviors polymorphically without knowing the view's internal setup.
4. **Single Responsibility Principle (SRP):** API request parsing is decoupled from GUI drawings. The SQL layer handles querying without directly updating layout components.

---

## 5. Database Schema & Design

The local SQLite relational cache stores operational states across 4 primary tables.

```text
======================================================================
1. TABLE: cached_rates
----------------------------------------------------------------------
Column Name   | Data Type   | Constraints
----------------------------------------------------------------------
currency      | TEXT        | PRIMARY KEY
rate          | REAL        | NOT NULL (Relative to USD Base)
last_updated  | TEXT        | NOT NULL (ISO 8601 Timestamp)

======================================================================
2. TABLE: conversion_history
----------------------------------------------------------------------
id            | INTEGER     | PRIMARY KEY AUTOINCREMENT
from_currency | TEXT        | NOT NULL
to_currency   | TEXT        | NOT NULL
from_amount   | REAL        | NOT NULL
to_amount     | REAL        | NOT NULL
rate          | REAL        | NOT NULL
timestamp     | TEXT        | NOT NULL

======================================================================
3. TABLE: rate_alerts
----------------------------------------------------------------------
id            | INTEGER     | PRIMARY KEY AUTOINCREMENT
from_currency | TEXT        | NOT NULL
to_currency   | TEXT        | NOT NULL
target_rate   | REAL        | NOT NULL
condition_type| TEXT        | NOT NULL ('ABOVE' or 'BELOW')
is_active     | INTEGER     | DEFAULT 1 (Boolean check flag)

======================================================================
4. TABLE: historical_rates
----------------------------------------------------------------------
date_str      | TEXT        | NOT NULL \  COMPOUND
from_currency | TEXT        | NOT NULL  | PRIMARY
to_currency   | TEXT        | NOT NULL  | KEY
rate          | REAL        | NOT NULL /
======================================================================
```

---

## 6. Exception Handling & Defense Strategy

The application guards against standard real-world runtime hazards:
- **Network Failures:** Threaded requests wrapped in `urllib.error.URLError` catch socket timeouts and offline connections, logging errors and updating the sidebar indicator status to yellow `[Offline Mode]`, shifting calculation calls to read cached SQLite values.
- **JSON Validation Errors:** Validates key entries inside API responses (`KeyError` and `json.JSONDecodeError` catches) to prevent crashing on empty responses.
- **Entry Box Input Validation:** Uses Tkinter entry register validation (`vcmd` on key-stroke matching) to filter input characters. Blocks double dots, negative values, and non-numeric letters at the entry widget level before they propagate.
- **Calculation Division Errors:** Catches `ZeroDivisionError` cases if USD rate maps to zero, gracefully logging outputs as 0.00 to avoid freezing the Tkinter mainloop.
- **Database Thread Collisions:** Wraps sqlite connections inside local transactional methods, closing handles immediately to prevent threading locks.
