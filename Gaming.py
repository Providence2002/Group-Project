from pathlib import Path
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DATABASE = Path(__file__).with_name("gaming_platform.db")


def connect():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def setup_database():
    db = connect()
    db.executescript(Path(__file__).with_name("schema.sql").read_text())
    db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS unique_user_game_review ON Reviews (User_ID, Game_ID)""")
    db.commit()
    db.close()


def rows(sql, values=()):
    db = connect()
    result = [dict(row) for row in db.execute(sql, values).fetchall()]
    db.close()
    return result

def save(sql, values=()):
    db = connect()
    try:
        cursor = db.execute(sql, values)
        db.commit()
        return cursor.lastrowid
    finally:
        db.close()

def record_exists(table, column, value):
    allowed = {("Users", "User_ID"), ("Games", "Game_ID")}
    
    if (table, column) not in allowed:
            raise ValueError(f"Invalid table/column combination:")
    result = rows(f"SELECT 1 FROM {table} WHERE {column} = ?", (value,))
    
    return len(result) > 0

@app.get("/")
def home():
    return jsonify({"message": "Gaming Social Platform API", "status": "running"})


# Users
@app.post("/users")
def add_user():
    data = request.get_json(silent=True) or {}
    username, email = data.get("username"), data.get("email")
    if not username or not email:
        return jsonify({"error": "username and email are required"}), 400
    try:
        user_id = save("INSERT INTO Users (Username, Email) VALUES (?, ?)",
                       (username.strip(), email.strip().lower()))
        return jsonify({"User_ID": user_id, "Username": username.strip(), "Email": email.strip().lower()}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "The Email entered already exists"}), 409


@app.get("/users")
def get_users():
    return jsonify(rows("SELECT * FROM Users ORDER BY User_ID"))


# Games
@app.post("/games")
def add_game():
    data = request.get_json(silent=True) or {}
    title, description = data.get("title"), data.get("description")
    if not title or not description:
        return jsonify({"error": "title and description are required"}), 400
    game_id = save("INSERT INTO Games (Title, Description) VALUES (?, ?)",
                   (title.strip(), description.strip()))
    return jsonify({"Game_ID": game_id, "Title": title, "Description": description}), 201


@app.get("/games")
def get_games():
    return jsonify(rows("SELECT * FROM Games ORDER BY Game_ID"))

@app.get("/games/<int:game_id>")
def get_game(game_id):
    result = rows("SELECT * FROM Games WHERE Game_ID = ?", (game_id,))
    if not result:
        return jsonify({"error": "Game not found"}), 404
    return jsonify(result[0]), 200



# Discussions
@app.post("/discussions")
def add_discussion():
    data = request.get_json(silent=True) or {}
    if not data.get("user_id") or not data.get("game_id"):
        return jsonify({"error": "user_id and game_id are required"}), 400
    if not record_exists("Users", "User_ID", data["user_id"]):
        return jsonify({"error": "User not found"}), 404
    if not record_exists("Games", "Game_ID", data["game_id"]):
        return jsonify({"error": "Game not found"}), 404
    
    discussion_id = save("""INSERT INTO Discussions (User_ID, Game_ID, Discussion_Text) VALUES (?, ?, ?)""",
                         (data["user_id"], data["game_id"], data.get("discussion_text", "")))
    return jsonify({"Discussion_ID": discussion_id}), 201


@app.get("/discussions")
def get_discussions():
    return jsonify(rows("SELECT * FROM Discussions ORDER BY Discussion_ID"))


# Reviews
@app.post("/reviews")
def add_review():
    data = request.get_json(silent=True) or {}

    if not data.get("user_id") or not data.get("game_id") or data.get("rating") is None:
        return jsonify({
            "error": "user_id, game_id and rating are required"
        }), 400

    try:
        rating = int(data["rating"])

        if rating < 1 or rating > 5:
            raise ValueError

    except (TypeError, ValueError):
        return jsonify({
            "error": "rating must be a whole number from 1 to 5"
        }), 400
    if not record_exists("Users", "User_ID", data["user_id"]):
        return jsonify({"error": "User not found"}), 404
    if not record_exists("Games", "Game_ID", data["game_id"]):
        return jsonify({"error": "Game not found"}), 404
    try:
        review_id = save(
            """INSERT INTO Reviews
               (User_ID, Game_ID, Rating_Value)
               VALUES (?, ?, ?)""",
            (data["user_id"], data["game_id"], rating)
        )

        return jsonify({"Review_ID": review_id}), 201

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "This user has already reviewed this game"
        }), 409
    



@app.get("/reviews")
def get_reviews():
    return jsonify(rows("SELECT * FROM Reviews ORDER BY Review_ID"))


# User-generated content (stores a URL; it does not upload a file)
@app.post("/content")
def add_content():
    data = request.get_json(silent=True) or {}
    required = ("user_id", "game_id", "content_type", "file_url")
    if any(not data.get(key) for key in required):
        return jsonify({"error": "user_id, game_id, content_type and file_url are required"}), 400
    content_id = save("""INSERT INTO User_Generated_Content
        (User_ID, Game_ID, Content_Type, File_URL) VALUES (?, ?, ?, ?)""",
        (data["user_id"], data["game_id"], data["content_type"], data["file_url"]))
    return jsonify({"Content_ID": content_id}), 201


@app.get("/content")
def get_content():
    return jsonify(rows("SELECT * FROM User_Generated_Content ORDER BY Content_ID"))


# Friendships
@app.post("/friendships")
def add_friend():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id")
    friend_id = data.get("friend_id")

    if not user_id or not friend_id:
        return jsonify({
            "error": "user_id and friend_id are required"
        }), 400

    if not record_exists("Users", "User_ID", user_id):
        return jsonify({"error": "User not found"}), 404

    if not record_exists("Users", "User_ID", friend_id):
        return jsonify({"error": "Friend not found"}), 404

    save(
        "INSERT INTO User_Friendships (User_ID, Friend_ID) VALUES (?, ?)",
        (user_id, friend_id)
    )

    return jsonify({"message": "Friendship added"}), 201


@app.get("/friendships")
def get_friends():
    return jsonify(rows("SELECT * FROM User_Friendships ORDER BY User_ID"))


# Achievements and awarding achievements to users
@app.post("/achievements")
def add_achievement():
    data = request.get_json(silent=True) or {}
    if not data.get("name") or not data.get("description"):
        return jsonify({"error": "name and description are required"}), 400
    achievement_id = save(
        "INSERT INTO Achievements (Achievement_Name, Description) VALUES (?, ?)",
        (data["name"], data["description"]))
    return jsonify({"Achievement_ID": achievement_id}), 201


@app.get("/achievements")
def get_achievements():
    return jsonify(rows("SELECT * FROM Achievements ORDER BY Achievement_ID"))


@app.post("/user-achievements")
def award_achievement():
    data = request.get_json(silent=True) or {}
    if not data.get("user_id") or not data.get("achievement_id"):
        return jsonify({"error": "user_id and achievement_id are required"}), 400
    save("INSERT INTO User_Achievements (User_ID, Achievement_ID) VALUES (?, ?)",
         (data["user_id"], data["achievement_id"]))
    return jsonify({"message": "Achievement awarded"}), 201


@app.get("/user-achievements")
def get_user_achievements():
    return jsonify(rows("SELECT * FROM User_Achievements ORDER BY User_ID"))


@app.errorhandler(sqlite3.IntegrityError)
def database_rule_error(error):
    return jsonify({"error": "Database rule failed: check IDs, unique values and required fields."}), 400

@app.get("/games/search")
def search_games():
    search_term = request.args.get("query", "")
    if not search_term:
        return jsonify({"error": "Search term is required"}), 400

    results = rows("SELECT * FROM Games WHERE Title LIKE ? OR Description LIKE ? ORDER BY Game_ID",
                   (f"%{search_term}%", f"%{search_term}%"))
    return jsonify(results), 200

@app.put("/games/<int:game_id>")
def update_game(game_id):
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    description = data.get("description")
    if not title or not description:
        return jsonify({"error": "title and description are required"}), 400

    existing_game = rows("SELECT * FROM Games WHERE Game_ID = ?", (game_id,))
    if not existing_game:
        return jsonify({"error": "Game not found"}), 404

    if title:
        save("UPDATE Games SET Title = ? WHERE Game_ID = ?", (title.strip(), game_id))
    if description:
        save("UPDATE Games SET Description = ? WHERE Game_ID = ?", (description.strip(), game_id))

    updated_game = rows("SELECT * FROM Games WHERE Game_ID = ?", (game_id,))
    return jsonify(updated_game[0]), 200

if __name__ == "__main__":
    setup_database()
    app.run(debug=True)
