from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient
from datetime import datetime
import dateutil.parser

app = Flask(__name__)

# ---------------------------------------------------------
# 1. DATABASE CONNECTION
# ---------------------------------------------------------
# This connects to your local MongoDB that you just checked in Compass
client = MongoClient('mongodb://localhost:27017/')

# Create (or connect to) a database named 'github_webhooks'
db = client['github_webhooks']

# Create (or connect to) a collection (table) named 'events'
collection = db['events']

# ---------------------------------------------------------
# 2. HELPER FUNCTION (FORMATTING)
# ---------------------------------------------------------
def format_timestamp(ts_string):
    """
    Converts GitHub's timestamp to the specific format requested:
    "1st April 2021 - 9:30 PM UTC"
    """
    try:
        if not ts_string:
            return datetime.utcnow().strftime("%d %B %Y - %I:%M %p UTC")
        
        # Parse the string into a datetime object
        dt = dateutil.parser.parse(ts_string)
        
        # Format the day with suffix (1st, 2nd, 3rd...)
        day = dt.day
        if 4 <= day <= 20 or 24 <= day <= 30:
            suffix = "th"
        else:
            suffix = ["st", "nd", "rd"][day % 10 - 1]
            
        formatted_date = dt.strftime(f"{day}{suffix} %B %Y - %I:%M %p UTC")
        return formatted_date
    except Exception as e:
        print(f"Date formatting error: {e}")
        return ts_string

# ---------------------------------------------------------
# 3. ROUTES (THE WEB SERVER)
# ---------------------------------------------------------

@app.route('/')
def index():
    # This serves the UI file (we will build this next)
    return render_template('index.html')

@app.route('/webhook', methods=['POST'])
def handle_webhook():
    """
    This is the Endpoint URL that GitHub will hit.
    It receives the JSON data, filters it, and saves to MongoDB.
    """
    data = request.json
    # GitHub sends the event type in the headers
    event_type = request.headers.get('X-GitHub-Event')

    mongo_data = {}

    # --- HANDLE PUSH ---
    if event_type == 'push':
        author = data['pusher']['name']
        to_branch = data['ref'].split('/')[-1] # e.g., "refs/heads/main" -> "main"
        timestamp = data['head_commit']['timestamp']
        request_id = data['head_commit']['id']
        
        mongo_data = {
            "request_id": request_id,
            "author": author,
            "action": "PUSH",
            "from_branch": None, # Push doesn't have a "from" branch in this context
            "to_branch": to_branch,
            "timestamp": format_timestamp(timestamp)
        }
        
    # --- HANDLE PULL REQUEST ---
    elif event_type == 'pull_request':
        pr = data['pull_request']
        action = data['action'] # opened, closed, synchronized, etc.
        
        author = pr['user']['login']
        from_branch = pr['head']['ref']
        to_branch = pr['base']['ref']
        timestamp = pr['updated_at']
        request_id = str(pr['id'])
        
        # Logic to distinguish PR vs MERGE
        if action == 'closed' and pr['merged'] == True:
            action_type = "MERGE"
        elif action == 'opened':
            action_type = "PULL_REQUEST"
        else:
            # We ignore other actions (like 'edited') to keep the DB clean
            return jsonify({"msg": "Action ignored"}), 200

        mongo_data = {
            "request_id": request_id,
            "author": author,
            "action": action_type,
            "from_branch": from_branch,
            "to_branch": to_branch,
            "timestamp": format_timestamp(timestamp)
        }

    else:
        return jsonify({"msg": "Event type not handled"}), 200

    # Insert into MongoDB
    collection.insert_one(mongo_data)
    print(f"✅ Saved {mongo_data['action']} event to MongoDB")

    return jsonify({"msg": "Event received successfully"}), 200

@app.route('/events', methods=['GET'])
def get_events():
    """
    The UI calls this every 15 seconds to get the latest data.
    We return the latest 10 events, sorted by newest first.
    """
    # Fetch from MongoDB (exclude the internal _id field)
    events = list(collection.find({}, {'_id': 0}).sort('_id', -1).limit(10))
    return jsonify(events)

if __name__ == '__main__':
    # Run the app on port 5000
    app.run(debug=True, port=5000)