# Project Slide Deck Outline

This file contains the slide-by-slide outlines for preparing your external PowerPoint presentation. It matches the presentation built directly inside your desktop application.

---

## Slide 1: Title Slide
* **Title:** CURRENCY PULSE — Advanced Analytics & Converter
* **Subtitle:** Object Oriented Programming Final Course Project
* **Presenter Names:** [Enter Your Team Names Here]
* **Key Visuals:** Screenshots of the main Dashboard and custom sidebar layout.
* **Talking Points:**
  - Introduce the core purpose: A modern, non-CRUD, finance analytics application.
  - Explain why this project was selected over standard management systems.
  - Highlighting standard Tkinter capabilities polished to look like a modern dashboard.

---

## Slide 2: Project Scope & Core Innovation
* **Title:** Project Scope & Design Philosophy
* **Subtitle:** Re-engineering desktop utility analytics
* **Bullet Points:**
  - **Live Synchronization:** Daemon threads query public APIs in the background without blocking the UI frame rates.
  - **Offline Caching:** Full calculations persist using a local SQLite rates cache when offline.
  - **Custom Graphics:** Coordinate mapping formulas on native Canvas draw detailed charts with tooltip hover trackers.
  - **Accessibility UX:** Search-as-you-type autocomplete widgets replace outdated drop-downs.
* **Talking Points:**
  - Mention that there are zero external plotting libraries (no matplotlib required, avoiding environment setup issues for the teacher).
  - Walk through the benefits of immediate recalculation as the user types.

---

## Slide 3: Software Architecture
* **Title:** Software Architecture
* **Subtitle:** Decoupled Model-View-Controller (MVC) Pattern
* **Bullet Points:**
  - **Model:** SQLite database caches live data and handles alerts registration.
  - **View:** Structured Tkinter UI frames inheriting standard attributes.
  - **Controller:** App manager handles navigation swaps, thread synchronization, and event handlers.
  - **Object Oriented Principles:** Clear utilization of Polymorphism, Encapsulation, and Inheritance.
* **Talking Points:**
  - Point out that separating database managers, API clients, and UI panels prevents duplicate code.
  - Mention that each view inherits from `tk.Frame` and encapsulates its own states.

---

## Slide 4: Robust Exception Handling
* **Title:** Exception Handling & Defense
* **Subtitle:** Self-healing structures against crashes
* **Bullet Points:**
  - **Network Failovers:** Catches URLError and HTTPError, shifting sync statuses to offline database caches.
  - **Numeric Sanitization:** Blocks double decimals, alphabet inputs, and negative symbols at the widget input level.
  - **Calculation Safety:** Prevents Division-by-Zero errors on base checks, returning clean fallback values.
  - **Database Thread Safety:** Manages local connection pools to prevent write conflicts during background updates.
* **Talking Points:**
  - Emphasize the try-except blocks wrapping the network fetch client.
  - Show how entering negative amounts or alphabets is blocked key-by-key in the text widgets.

---

## Slide 5: Project Demo & Code Walkthrough
* **Title:** Core Features Demonstration
* **Subtitle:** Live UI walkthrough
* **Bullet Points:**
  - **Live Dashboard:** Instant conversions, autocomplete selection, and currency swap functions.
  - **Interactive Analytics:** Volatility trends, minimum/maximum indicators, and mouse-hover tooltip dots.
  - **Matrix Grid:** Tabular comparisons against multiple global targets.
  - **Rate Center:** Setting custom target alerts that trigger popup visual boxes and de-activate.
* **Talking Points:**
  - Launch the application live to demonstrate the features to the teacher.
  - Show the built-in presentation slide viewer inside the application.
