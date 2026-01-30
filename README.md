# TechStaX Webhook Receiver

This project is a Flask-based webhook receiver that listens for GitHub actions, stores them in MongoDB, and displays them on a real-time dashboard.

## Features
* **Event Handling:** Captures `PUSH`, `PULL_REQUEST`, and `MERGE` events.
* **Persistence:** Stores strict schema data in MongoDB (Author, Request ID, Timestamp, Branches).
* **Real-time UI:** Polls the database every 15 seconds to update the dashboard without page reloads.

## Tech Stack
* **Backend:** Python (Flask)
* **Database:** MongoDB
* **Frontend:** HTML/CSS/JavaScript
* **Tunneling:** ngrok (for local development)

## How to Run

1.  **Prerequisites:** Ensure Python and MongoDB are installed and running.
2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Start the Server:**
    ```bash
    python app.py
    ```
4.  **Access the Dashboard:**
    Open `http://localhost:5000` in your browser.