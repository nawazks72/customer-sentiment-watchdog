# ---------------------------------------------------------
#  app.py — Customer Sentiment Watchdog (Flask Backend)
# ---------------------------------------------------------

from flask import Flask, render_template, request, jsonify
from textblob import TextBlob
import sqlite3
import os
from googleapiclient.discovery import build
import csv
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------
# 🔑 YouTube API Key
# ---------------------------------------------------------
# ---------------------------------------------------------
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

app = Flask(__name__)

# ---------------------------------------------------------
# 1️⃣ DATABASE SETUP (SQLite)
# ---------------------------------------------------------

DB_NAME = "sentiments.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sentiment_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_input TEXT,
            polarity REAL,
            sentiment TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()

# ---------------------------------------------------------
# 2️⃣ ROUTES — FRONTEND
# ---------------------------------------------------------

@app.route('/')
def home():
    return render_template('index.html')

# ---------------------------------------------------------
# 3️⃣ TEXT SENTIMENT — FORM SUBMISSION
# ---------------------------------------------------------

@app.route('/analyze', methods=['POST'])
def analyze():
    user_input = request.form.get('textInput')

    if not user_input:
        return "⚠️ Please enter some text first!", 400

    blob = TextBlob(user_input)
    polarity = blob.sentiment.polarity

    if polarity > 0.2:
        sentiment = "Positive"
    elif polarity < -0.2:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO sentiment_data (user_input, polarity, sentiment)
        VALUES (?, ?, ?)
    """, (user_input, polarity, sentiment))
    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        text=user_input,
        polarity=round(polarity, 3),
        sentiment=sentiment
    )

# ---------------------------------------------------------
# 4️⃣ TEXT SENTIMENT — AJAX REQUEST
# ---------------------------------------------------------

@app.route('/analyze_ajax', methods=['POST'])
def analyze_ajax():
    data = request.get_json()
    user_input = data.get("textInput", "")

    if not user_input.strip():
        return jsonify({"error": "Please enter some text."})

    blob = TextBlob(user_input)
    polarity = blob.sentiment.polarity

    if polarity > 0.2:
        sentiment = "Positive"
    elif polarity < -0.2:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO sentiment_data (user_input, polarity, sentiment)
        VALUES (?, ?, ?)
    """, (user_input, polarity, sentiment))
    conn.commit()
    conn.close()

    return jsonify({
        "text": user_input,
        "polarity": round(polarity, 3),
        "sentiment": sentiment
    })

# ---------------------------------------------------------
# 5️⃣ FILE UPLOAD SENTIMENT (TXT, CSV) — NOW SAVES TO DATABASE
# ---------------------------------------------------------

@app.route('/analyze_file', methods=['POST'])
def analyze_file():
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file uploaded."})

    filename = file.filename.lower()
    results = []
    positive = neutral = negative = 0

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # ---- TXT import ----
    if filename.endswith(".txt"):
        lines = file.read().decode("utf-8").splitlines()

        for line in lines:
            blob = TextBlob(line)
            polarity = blob.sentiment.polarity

            if polarity > 0.2:
                sentiment = "Positive"
                positive += 1
            elif polarity < -0.2:
                sentiment = "Negative"
                negative += 1
            else:
                sentiment = "Neutral"
                neutral += 1

            # Save each line in DB
            cursor.execute("""
                INSERT INTO sentiment_data (user_input, polarity, sentiment)
                VALUES (?, ?, ?)
            """, (line, polarity, sentiment))

            results.append({
                "text": line,
                "polarity": round(polarity, 3),
                "sentiment": sentiment
            })

        conn.commit()
        conn.close()

        return jsonify({
            "total": len(lines),
            "positive": positive,
            "neutral": neutral,
            "negative": negative,
            "results": results
        })

    # ---- CSV import ----
    elif filename.endswith(".csv"):
        rows = file.stream.read().decode("utf-8").splitlines()
        reader = csv.reader(rows)

        for row in reader:
            if not row:
                continue
            text = row[0]

            blob = TextBlob(text)
            polarity = blob.sentiment.polarity

            if polarity > 0.2:
                sentiment = "Positive"
                positive += 1
            elif polarity < -0.2:
                sentiment = "Negative"
                negative += 1
            else:
                sentiment = "Neutral"
                neutral += 1

            # Save each row in DB
            cursor.execute("""
                INSERT INTO sentiment_data (user_input, polarity, sentiment)
                VALUES (?, ?, ?)
            """, (text, polarity, sentiment))

            results.append({
                "text": text,
                "polarity": round(polarity, 3),
                "sentiment": sentiment
            })

        conn.commit()
        conn.close()

        return jsonify({
            "total": len(results),
            "positive": positive,
            "neutral": neutral,
            "negative": negative,
            "results": results
        })

    return jsonify({"error": "Only TXT or CSV supported."})

# ---------------------------------------------------------
# 6️⃣ DASHBOARD DATA
# ---------------------------------------------------------

@app.route('/dashboard_data')
def dashboard_data():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sentiment, COUNT(*)
        FROM sentiment_data 
        GROUP BY sentiment
    """)
    rows = cursor.fetchall()
    conn.close()

    data = {"Positive": 0, "Negative": 0, "Neutral": 0}
    for sentiment, count in rows:
        data[sentiment] = count

    data["total"] = sum(data.values())
    return jsonify(data)

# ---------------------------------------------------------
# 7️⃣ YOUTUBE SENTIMENT ANALYSIS
# ---------------------------------------------------------

@app.route('/analyze_youtube', methods=['POST'])
def analyze_youtube():
    data = request.get_json()
    video_url = data.get("video_url", "")

    video_id = None
    if "v=" in video_url:
        video_id = video_url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in video_url:
        video_id = video_url.split("youtu.be/")[1].split("?")[0]

    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

    video_req = youtube.videos().list(part="statistics", id=video_id)
    video_res = video_req.execute()

    if not video_res["items"]:
        return jsonify({"error": "Video not found"}), 404

    stats = video_res["items"][0]["statistics"]
    like_count = int(stats.get("likeCount", 0))

    comment_req = youtube.commentThreads().list(
        part="snippet",
        videoId=video_id,
        maxResults=50,
        textFormat="plainText"
    )
    comment_res = comment_req.execute()

    positive = negative = neutral = 0
    total_polarity = 0
    comments_output = []

    for item in comment_res.get("items", []):
        c = item["snippet"]["topLevelComment"]["snippet"]
        text = c["textDisplay"]
        likes = int(c.get("likeCount", 0))

        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        total_polarity += polarity

        if polarity > 0.2:
            sentiment = "Positive"
            positive += 1
        elif polarity < -0.2:
            sentiment = "Negative"
            negative += 1
        else:
            sentiment = "Neutral"
            neutral += 1

        comments_output.append({
            "text": text,
            "likes": likes,
            "sentiment": sentiment,
            "polarity": round(polarity, 3)
        })

    total_comments = positive + neutral + negative
    avg_polarity = total_polarity / total_comments if total_comments else 0

    weight_factor = (like_count / (like_count + 1)) * avg_polarity

    if weight_factor > 0.2:
        overall = "Positive"
    elif weight_factor < -0.2:
        overall = "Negative"
    else:
        overall = "Neutral"

    return jsonify({
        "video_id": video_id,
        "likes": like_count,
        "total_comments": total_comments,
        "positive": positive,
        "neutral": neutral,
        "negative": negative,
        "overall_sentiment": overall,
        "comments": comments_output[:10]
    })

# ---------------------------------------------------------
# 8️⃣ RUN SERVER
# ---------------------------------------------------------

if __name__ == '__main__':
    app.run(debug=True)