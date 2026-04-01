# Cognitive Overload Detection System

## Overview

This project is a real-time cognitive overload detection system based on user interaction behaviour. It analyzes keyboard activity, mouse usage, scrolling, window switching, and idle time to estimate cognitive load and detect overload events.

The system operates on fixed time windows and uses unsupervised learning to model normal behaviour and identify anomalies.

---

## How It Works

### 1. Data Collection

User interaction data is collected using a custom logger that records:

* Keypress activity
* Mouse clicks and movement
* Scrolling behaviour
* Window and application switching
* Idle time

Each session is divided into 30-second windows.

---

### 2. Feature Engineering

Raw logs are processed into structured features such as:

* total_keypresses
* total_mouse_clicks
* total_scrolls
* total_window_switches
* total_app_switches
* idle_events
* event_count
* avg_time_between_events

These features represent behavioural patterns for each time window.

---

### 3. Modeling

#### (i) Behaviour Clustering (GMM)

A Gaussian Mixture Model (GMM) is used to learn normal behavioural patterns such as focused work, multitasking, and idle behaviour.

#### (ii) Anomaly Detection (Isolation Forest)

An Isolation Forest model detects abnormal behaviour that may indicate cognitive overload.

#### (iii) Cognitive Load Score

A combined heuristic score is computed:

* 60% Isolation Forest score
* 40% GMM likelihood

Windows exceeding a threshold are flagged as overload.

---

## Project Structure

```text
.
├── app.py                     # Streamlit dashboard
├── live_monitor.py            # Real-time prediction system
├── analysis/                  # Feature processing and trained models
│   ├── aggregate_behaviour.py
│   ├── combine_sessions.py
│   ├── train_models.py
│   ├── gmm.pkl
│   ├── isolation_forest.pkl
│   └── scaler.pkl
├── logger/                     # Data collection scripts
│   └── behaviour_logger.py
├── data/
│   └── master_dataset.csv      # Processed dataset
```

---

## How to Run

Run the Streamlit app:

```bash
streamlit run app.py
```

Run live monitoring:

```bash
python live_monitor.py
```

---

## Key Features

* Real-time cognitive load monitoring
* Behaviour-based analysis (no manual labels)
* Unsupervised learning approach (GMM + Isolation Forest)
* Window-based activity segmentation
* Interactive visualization using Streamlit

---

## Dataset

* 23 sessions recorded (15–30 minutes each)
* 1150 time windows (30 seconds each)
* Only 24 windows show overload ( ~2.1% highly imbalanced, realistic data)

Raw session logs are not included. The repository contains the processed dataset (`master_dataset.csv`).

---

## Author

Vanshika Barua
