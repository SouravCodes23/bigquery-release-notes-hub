# BigQuery Release Notes Hub & Social Compiler

A beautiful, premium web application built using **Python Flask** and **Vanilla HTML, CSS, and JavaScript** that fetches, parses, and formats the Google Cloud BigQuery Release Notes feed. It includes features to filter, search, select, and draft posts to share updates directly on X (Twitter).

---

## 🌟 Key Features

*   **Granular Parsing**: The backend fetches the official XML Atom feed and splits compound entries by `<h3>` headings. This divides grouped release dates into discrete, manageable updates (Features, Announcements, Changes, Breaking, Deprecations, Issues).
*   **Sleek Glassmorphism UI**: A modern dark mode dashboard featuring smooth hover animations, radial light glow gradients, and type-coded badge elements.
*   **Live Search & Filtering**: Instant, client-side searching and type filtering across all release notes.
*   **Asynchronous Refresh**: A manual **Refresh Feed** button equipped with an SVG spinner that forces the backend to bypass its cache and fetch fresh release notes.
*   **Smart Caching**: In-memory caching stores the feed for 15 minutes by default to maximize load speed and avoid hitting GCP rate-limits.
*   **Multi-Selection Dock**: Select one or more cards to copy text previews or draft a compiled batch post.
*   **X (Twitter) Composer Modal**: 
    *   Generates a structured post draft pre-populated with details (Title, Type, Date, Link).
    *   **Smart Capping**: Auto-truncates text so drafts stay within Twitter's 280-character limit (accounting for URL weights).
    *   **Dynamic Hashtag Chips**: Click suggestions (`#BigQuery`, `#GoogleCloud`, `#GCP`) to toggle them dynamically in the tweet.
    *   **Twitter Web Intent Integration**: Launches the official X composer directly with your final text without needing API key registrations.

---

## 📁 Project Structure

```text
bigquery_release_notes_app/
├── app.py              # Flask server, caching system, and XML parser
├── requirements.txt    # Python dependencies
├── README.md           # Instructions and documentation
├── test_app.py         # Local parser integration test script
└── templates/
    └── index.html      # Responsive dashboard UI (HTML/CSS/JS)
```

---

## 🚀 Setup and Run Instructions

### 1. Install Dependencies
Make sure you have Python 3 installed. Navigate to the project directory in your terminal and run:

```bash
pip install -r requirements.txt
```

### 2. Start the Server
Run the Flask server:

```bash
python app.py
```

By default, Flask will spin up a development server on:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

### 3. Verification
You can also run the quick integration test script to verify connection to the feed:

```bash
python test_app.py
```
