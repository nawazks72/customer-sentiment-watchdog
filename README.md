# Customer Sentiment Watchdog

A powerful Flask-based application for analyzing sentiment from text, uploaded files, and YouTube comments.

## 🚀 Features

*   **Real-time Text Analysis**: Analyze sentiment (Positive, Negative, Neutral) of text input instantly.
*   **File Analysis**: Upload `.txt` or `.csv` files for bulk sentiment analysis.
*   **Dashboard Visualization**: View sentiment trends and statistics via an interactive dashboard.
*   **YouTube Comment Analysis**: Analyze the sentiment of comments on any YouTube video.
*   **Database Integration**: All analysis results are stored in a SQLite database for persistence.

## 🛠️ Tech Stack

*   **Backend**: Flask (Python)
*   **NLP**: TextBlob
*   **Database**: SQLite
*   **API**: YouTube Data API v3
*   **Frontend**: HTML, CSS, JavaScript (AJAX)

## 📦 Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/nawazks72/customer-sentiment-watchdog.git
    cd customer-sentiment-watchdog-main
    ```

2.  **Create a virtual environment** (optional but recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## ⚙️ Configuration

### YouTube API Key
The application requires a YouTube Data API key to fetch comments.

1.  Go to the [Google Cloud Console](https://console.cloud.google.com/).
2.  Create a new project and enable the **YouTube Data API v3**.
3.  Create an API key (Credentials).
4.  Create a `.env` file in the project root and add your key:

    ```env
    YOUTUBE_API_KEY=YOUR_API_KEY_HERE
    ```

> [!IMPORTANT]
> The `.env` file is git-ignored to keep your API key secure. Do not commit it to version control.

## 🏃 Usage

1.  **Run the application**:
    ```bash
    python app.py
    ```

2.  **Open your browser** and navigate to:
    ```
    http://127.0.0.1:5000
    ```

3.  **Explore the features**:
    *   **Home**: Enter text for quick analysis.
    *   **File Upload**: Upload a dataset for bulk analysis.
    *   **YouTube**: Paste a video URL to analyze comments.
    *   **Dashboard**: View the overall sentiment distribution.

## 📂 Project Structure

```
customer-sentiment-watchdog/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── sentiments.db       # SQLite database (auto-generated)
├── static/             # CSS, Images, JS
├── templates/          # HTML templates
└── venv/               # Virtual environment
```

## 📄 License

This project is open-source and available for educational purposes.
