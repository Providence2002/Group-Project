# Gaming Social Platform API (CMP5387, Group G37)

A Flask web service backed by SQLite for a gaming community: users, games,
discussions, reviews, user-generated content, achievements and a friend
(follow) system. The client is a Bruno collection.

---

## 1. Design mapping

### Database (finalised design)

The database is created from `schema.sql`. It has 8 tables, based on the
group's relational table design from D2:

| Table | Key | Purpose |
| --- | --- | --- |
| `Users` | `User_ID` | Accounts. `Username` and `Email` are unique and required |
| `Games` | `Game_ID` | Game catalogue: title and description |
| `Discussions` | `Discussion_ID` | A user's discussion post about a game |
| `Reviews` | `Review_ID` | A rating of 1 to 5. One review per user per game |
| `User_Generated_Content` | `Content_ID` | Content (type + file URL) a user posts for a game |
| `User_Friendships` | (`User_ID`, `Friend_ID`) | One-way follows. Composite key stops duplicates, CHECK stops self-follows |
| `Achievements` | `Achievement_ID` | Achievements that can be earned |
| `User_Achievements` | (`User_ID`, `Achievement_ID`) | Which user has earned which achievement |

Foreign keys are enforced (`PRAGMA foreign_keys = ON`), and deleting a user
or game removes the rows that depend on it (`ON DELETE CASCADE`).

### Endpoints

| Method | Route | What it does |
| --- | --- | --- |
| GET | `/` | Check the API is running |
| POST | `/users` | Create a user (`username`, `email`) |
| GET | `/users` | List users |
| POST | `/games` | Add a game (`title`, `description`) |
| GET | `/games` | List games |
| GET | `/games/{id}` | One game |
| GET | `/games/search?query=` | Search titles and descriptions |
| PUT | `/games/{id}` | Update a game's title and description |
| POST | `/discussions` | Start a discussion (`user_id`, `game_id`, `discussion_text`) |
| GET | `/discussions` | List discussions |
| POST | `/reviews` | Review a game (`user_id`, `game_id`, `rating` 1 to 5) |
| GET | `/reviews` | List reviews |
| POST | `/content` | Post content (`user_id`, `game_id`, `content_type`, `file_url`) |
| GET | `/content` | List content |
| POST | `/friendships` | Follow a user (`user_id`, `friend_id`) |
| GET | `/friendships` | List every follow |
| GET | `/users/{id}/friends` | List who a user follows |
| DELETE | `/users/{id}/friends/{friend_id}` | Unfollow a user |
| POST | `/achievements` | Create an achievement (`name`, `description`) |
| GET | `/achievements` | List achievements |
| POST | `/user-achievements` | Award an achievement (`user_id`, `achievement_id`) |
| GET | `/user-achievements` | List awarded achievements |

### Changes from the D2 design

- **No login.** Authentication, sessions and password endpoints were not
  built, so the acting user is sent as `user_id` in the request body.
- **Not built:** collections, messages and notifications. The group agreed
  to leave them out rather than add them half-finished.
- **Routes have no `/api/v1` prefix**, unlike the D2 endpoint inventory.
- **Friendships** use a composite key (`User_ID`, `Friend_ID`) instead of a
  separate `Friendship_ID`, so the database itself rejects duplicate follows.

---

## 2. Reproducibility

### Requirements

- **Python 3.9 or newer.** Tested on Python 3.10.12 and 3.11.
- **Flask 3.1.3**, the only dependency, listed in `requirements.txt`.
  SQLite comes with Python, so nothing else needs installing.
- **Bruno** (free API client) to run the tests: <https://www.usebruno.com/downloads>

### Installation on a clean machine

Open a terminal in the project folder (the one with `Gaming.py`).

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell)**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The first line makes a virtual environment (a private copy of Python for
this project), the second switches to it, and the third installs Flask.

### Database creation

There is nothing to set up by hand. When the app starts, it runs
`schema.sql` and creates `gaming_platform.db` next to `Gaming.py`.
Every table is created with `CREATE TABLE IF NOT EXISTS`, so restarting
keeps existing data.

To start again with an empty database, stop the app, delete
`gaming_platform.db`, and start it again.

### Starting the application

With the virtual environment active:

```bash
python Gaming.py
```

The API runs at **http://127.0.0.1:5000**. Open that address in a browser
and you should see `{"message": "Gaming Social Platform API", "status": "running"}`.

Use `python Gaming.py`, not `flask run`. The database is only created
when the file is run directly.

**macOS note:** if you get "Address already in use" on port 5000, it is
usually AirPlay Receiver. Turn it off in System Settings → General →
AirDrop & Handoff, then start the app again.

### Running the Bruno collection

1. Start the API (above) and leave it running.
2. Open Bruno, choose **Open Collection**, and select the `bruno` folder in
   this project.
3. In the top right, set the environment to **Local**.
4. Right-click a folder (for example **Friend System**) and choose **Run**,
   then **Run Collection**.

Each folder creates its own test data first, so it works on an empty or a
used database. Run a whole folder rather than single requests, because
later requests use ids saved by the earlier ones.

To run the tests from a terminal instead (needs Node.js):

```bash
cd bruno
npx @usebruno/cli run "Friend System" --env Local
```

### Bruno test folders

| Folder | Owner | Requests | Checks |
| --- | --- | --- | --- |
| Friend System | Osama Khalik | 22 | 46 |

---

## 3. Known limitations

- No authentication: any client can act as any user by changing `user_id`.
- Lists return every row with no paging.
- Database rule failures not caught by an endpoint return a general 400
  error from the app's global handler.
- Creating a user with a username that is already taken returns the
  message "The Email entered already exists" (the status, 409, is correct).

## 4. AI use

AI use is declared in `AI_USAGE.md` and in code comments, as the module brief requires.
