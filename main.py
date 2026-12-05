"""CineCompass: a menu-driven movie catalogue and recommendation project."""
import random
from datetime import date
from mysql.connector import Error
from database import get_connection, initialize_database

current_user = None

def run_query(query, params=(), fetch="all", commit=False):
    """Run a parameterized query and always close its cursor/connection."""
    con = get_connection()
    cur = con.cursor()
    try:
        cur.execute(query, params)
        if commit:
            con.commit()
            return cur.lastrowid
        if fetch == "one":
            return cur.fetchone()
        return cur.fetchall()
    except Error:
        if commit:
            con.rollback()
        raise
    finally:
        cur.close()
        con.close()

def print_movie_rows(rows):
    if not rows:
        print("No matching movies found.")
        return
    print("-" * 90)
    print(f"{'ID':<5}{'Movie':<30}{'Genre':<15}{'Mood':<15}{'Year':<8}{'IMDb'}")
    print("-" * 90)
    for row in rows:
        print(f"{row[0]:<5}{row[1]:<30}{row[2]:<15}{row[3]:<15}{row[4]:<8}{row[5]}")

def register_user():
    print("\n--- Register User ---")
    try:
        user_id = int(input("Enter a new User ID: "))
        username = input("Enter Username: ").strip()
        password = input("Create Password: ")
        favorite_genre = input("Favourite Genre: ").strip().title()
        if not username or not password or not favorite_genre:
            print("All fields are required.")
            return
        exists = run_query(
            "SELECT user_id FROM users WHERE user_id=%s OR username=%s",
            (user_id, username), fetch="one"
        )
        if exists:
            print("User ID or username already exists.")
            return
        run_query(
            """INSERT INTO users (user_id, username, password, favorite_genre)
               VALUES (%s, %s, %s, %s)""",
            (user_id, username, password, favorite_genre), commit=True
        )
        print("Registration successful!")
    except ValueError:
        print("User ID must be numeric.")

def login():
    global current_user
    try:
        uid = int(input("Enter User ID: "))
        password = input("Enter Password: ")
        row = run_query(
            "SELECT user_id, username FROM users WHERE user_id=%s AND password=%s",
            (uid, password), fetch="one"
        )
        if row:
            current_user = uid
            print(f"Login successful! Welcome, {row[1]}.")
        else:
            print("Invalid User ID or Password.")
    except ValueError:
        print("User ID must be numeric.")

def logout():
    global current_user
    if current_user is None:
        print("No user is currently logged in.")
    else:
        current_user = None
        print("Logged out successfully.")

def view_profile():
    if current_user is None:
        print("Please login first.")
        return
    row = run_query(
        "SELECT user_id, username, favorite_genre FROM users WHERE user_id=%s",
        (current_user,), fetch="one"
    )
    if row:
        print("\n------ PROFILE ------")
        print("User ID         :", row[0])
        print("Username        :", row[1])
        print("Favourite Genre :", row[2])

def add_movie():
    print("\n--- Add Movie ---")
    try:
        movie_id = int(input("Movie ID: "))
        name = input("Movie Name: ").strip()
        genre = input("Genre: ").strip().title()
        mood = input("Mood: ").strip().title()
        year = int(input("Release Year: "))
        rating = float(input("IMDb Rating: "))
        if not name or not genre or not mood:
            print("Movie name, genre and mood are required.")
            return
        if not 0 <= rating <= 10:
            print("IMDb rating must be between 0 and 10.")
            return
        run_query(
            """INSERT INTO movies
               (movie_id, movie_name, genre, mood, release_year, imdb_rating)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (movie_id, name, genre, mood, year, rating), commit=True
        )
        print("Movie added successfully!")
    except ValueError:
        print("Please enter valid numeric values.")
    except Error as err:
        print("Could not add movie:", err)

def view_movies():
    rows = run_query(
        """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
           FROM movies ORDER BY imdb_rating DESC"""
    )
    print_movie_rows(rows)

def search_movie():
    print("\nSearch By:\n1. Title\n2. Genre\n3. Mood")
    try:
        choice = int(input("Choice: "))
        if choice == 1:
            term = input("Movie Name: ").strip()
            query, params = (
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies WHERE movie_name LIKE %s ORDER BY imdb_rating DESC""",
                (f"%{term}%",)
            )
        elif choice == 2:
            term = input("Genre: ").strip().title()
            query, params = (
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies WHERE genre=%s ORDER BY imdb_rating DESC""", (term,)
            )
        elif choice == 3:
            term = input("Mood: ").strip().title()
            query, params = (
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies WHERE mood=%s ORDER BY imdb_rating DESC""", (term,)
            )
        else:
            print("Invalid choice.")
            return
        print_movie_rows(run_query(query, params))
    except ValueError:
        print("Please enter 1, 2 or 3.")

def sort_movies():
    print("\n1. Oldest to Newest\n2. Newest to Oldest")
    try:
        choice = int(input("Choice: "))
        if choice == 1:
            direction = "ASC"
        elif choice == 2:
            direction = "DESC"
        else:
            print("Invalid choice.")
            return
        rows = run_query(
            f"""SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                FROM movies ORDER BY release_year {direction}"""
        )
        print_movie_rows(rows)
    except ValueError:
        print("Please enter 1 or 2.")

def view_genres():
    rows = run_query("SELECT genre_id, genre_name FROM genres ORDER BY genre_id")
    print("\nAvailable Genres")
    print("-" * 25)
    for row in rows:
        print(f"{row[0]}. {row[1]}")

def watch_movie():
    if current_user is None:
        print("Please login first.")
        return
    try:
        movie_id = int(input("Movie ID you watched: "))
        movie = run_query(
            "SELECT movie_id, movie_name FROM movies WHERE movie_id=%s",
            (movie_id,), fetch="one"
        )
        if not movie:
            print("Movie not found.")
            return
        rating_text = input("Your rating out of 10 (press Enter to skip): ").strip()
        rating = int(rating_text) if rating_text else None
        if rating is not None and not 0 <= rating <= 10:
            print("Rating must be between 0 and 10.")
            return
        run_query(
            """INSERT INTO watch_history (user_id, movie_id, user_rating, watch_date)
               VALUES (%s, %s, %s, %s)""",
            (current_user, movie_id, rating, date.today()), commit=True
        )
        print(f"Added {movie[1]} to your watch history.")
    except ValueError:
        print("Enter a valid movie ID and rating.")
    except Error as err:
        print("Could not update watch history:", err)

def view_watch_history():
    if current_user is None:
        print("Please login first.")
        return
    rows = run_query(
        """SELECT movies.movie_name, watch_history.user_rating, watch_history.watch_date
           FROM watch_history
           JOIN movies ON watch_history.movie_id = movies.movie_id
           WHERE watch_history.user_id=%s
           ORDER BY watch_history.watch_date DESC""",
        (current_user,)
    )
    if not rows:
        print("Your watch history is currently empty.")
        return
    print("\n" + "-" * 60)
    print(f"{'Movie':<30}{'Your Rating':<15}{'Watch Date'}")
    print("-" * 60)
    for row in rows:
        print(f"{row[0]:<30}{str(row[1] if row[1] is not None else '—'):<15}{row[2].strftime('%d-%m-%Y')}")

def add_favorite():
    if current_user is None:
        print("Please login first.")
        return
    try:
        movie_id = int(input("Movie ID to add to favourites: "))
        movie = run_query("SELECT movie_id FROM movies WHERE movie_id=%s", (movie_id,), fetch="one")
        if not movie:
            print("Movie not found.")
            return
        existing = run_query(
            "SELECT fav_id FROM favorites WHERE user_id=%s AND movie_id=%s",
            (current_user, movie_id), fetch="one"
        )
        if existing:
            print("Movie is already in your favourites.")
            return
        run_query(
            "INSERT INTO favorites (user_id, movie_id) VALUES (%s, %s)",
            (current_user, movie_id), commit=True
        )
        print("Movie successfully added to favourites!")
    except ValueError:
        print("Movie ID must be a number.")
    except Error as err:
        print("Could not add favourite:", err)

def view_favorites():
    if current_user is None:
        print("Please login first.")
        return
    rows = run_query(
        """SELECT movies.movie_name, movies.genre, movies.imdb_rating
           FROM favorites JOIN movies ON favorites.movie_id=movies.movie_id
           WHERE favorites.user_id=%s ORDER BY movies.movie_name""",
        (current_user,)
    )
    if not rows:
        print("Your favourites list is empty.")
        return
    print("-" * 60)
    print(f"{'Movie':<30}{'Genre':<15}{'IMDb'}")
    print("-" * 60)
    for row in rows:
        print(f"{row[0]:<30}{row[1]:<15}{row[2]}")

def recommend_movies():
    print("\n--- Recommendation Menu ---")
    print("1. Personalised Recommendations")
    print("2. Filter By Genre")
    print("3. Filter By Mood")
    print("4. Hybrid (Genre + Mood)")
    print("5. Top 5 IMDb")
    print("6. Surprise Me!")
    try:
        choice = int(input("Choice: "))
        if choice == 1:
            if current_user is None:
                print("Please login first for personalised recommendations.")
                return
            user = run_query(
                "SELECT favorite_genre FROM users WHERE user_id=%s",
                (current_user,), fetch="one"
            )
            genre = user[0]
            rows = run_query(
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies WHERE genre=%s
                   AND movie_id NOT IN (
                       SELECT movie_id FROM watch_history WHERE user_id=%s
                   ) ORDER BY imdb_rating DESC LIMIT 5""",
                (genre, current_user)
            )
            if not rows:
                rows = run_query(
                    """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                       FROM movies WHERE genre=%s ORDER BY imdb_rating DESC LIMIT 5""",
                    (genre,)
                )
        elif choice == 2:
            genre = input("Genre: ").strip().title()
            rows = run_query(
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies WHERE genre=%s ORDER BY imdb_rating DESC""", (genre,)
            )
        elif choice == 3:
            mood = input("Mood: ").strip().title()
            rows = run_query(
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies WHERE mood=%s ORDER BY imdb_rating DESC""", (mood,)
            )
        elif choice == 4:
            genre = input("Genre: ").strip().title()
            mood = input("Mood: ").strip().title()
            rows = run_query(
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies WHERE genre=%s AND mood=%s ORDER BY imdb_rating DESC""",
                (genre, mood)
            )
        elif choice == 5:
            rows = run_query(
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies ORDER BY imdb_rating DESC LIMIT 5"""
            )
        elif choice == 6:
            all_movies = run_query(
                """SELECT movie_id, movie_name, genre, mood, release_year, imdb_rating
                   FROM movies"""
            )
            rows = [random.choice(all_movies)] if all_movies else []
        else:
            print("Invalid choice.")
            return
        print("\nRecommended Movies")
        print_movie_rows(rows)
    except ValueError:
        print("Please enter a valid number.")

def analytics():
    print("\n------ ANALYTICS ------")
    print("Total Movies          :", run_query("SELECT COUNT(*) FROM movies", fetch="one")[0])
    print("Registered Users      :", run_query("SELECT COUNT(*) FROM users", fetch="one")[0])
    print("Total Movies Watched  :", run_query("SELECT COUNT(*) FROM watch_history", fetch="one")[0])
    average = run_query("SELECT AVG(user_rating) FROM watch_history", fetch="one")[0]
    print("Average User Rating   :", round(float(average), 2) if average is not None else "N/A")
    genre_data = run_query(
        """SELECT movies.genre, COUNT(watch_history.history_id) AS watch_count
           FROM watch_history JOIN movies ON watch_history.movie_id=movies.movie_id
           GROUP BY movies.genre ORDER BY watch_count DESC"""
    )
    print("\nMost Watched Genres:")
    if genre_data:
        for genre, count in genre_data:
            print(f"  {genre:<15}: {count} watches")
    else:
        print("  No watch history available yet.")
    top = run_query(
        "SELECT movie_name, imdb_rating FROM movies ORDER BY imdb_rating DESC LIMIT 1",
        fetch="one"
    )
    if top:
        print(f"\nHighest Rated Movie: {top[0]} ({top[1]} IMDb)")

def main():
    global current_user
    try:
        initialize_database()
        print("CineCompass database is ready.")
        while True:
            print("\n" + "=" * 60)
            print("                    CINECOMPASS")
            print("=" * 60)
            print("1. Register User       9. Watch Movie")
            print("2. Login              10. View Watch History")
            print("3. Logout             11. Add to Favourites")
            print("4. View Profile        12. View Favourites")
            print("5. Add Movie           13. View Genres")
            print("6. View Movies         14. Get Recommendations")
            print("7. Search Movie        15. Analytics Dashboard")
            print("8. Sort Movies         16. Exit")
            print("=" * 60)
            try:
                choice = int(input("Enter your option (1-16): "))
            except ValueError:
                print("Please enter a number from 1 to 16.")
                continue

            actions = {
                1: register_user, 2: login, 3: logout, 4: view_profile,
                5: add_movie, 6: view_movies, 7: search_movie, 8: sort_movies,
                9: watch_movie, 10: view_watch_history, 11: add_favorite,
                12: view_favorites, 13: view_genres, 14: recommend_movies,
                15: analytics,
            }
            if choice == 16:
                print("Thank you for using CineCompass. Goodbye!")
                break
            action = actions.get(choice)
            if action:
                action()
            else:
                print("Invalid choice! Please enter a number between 1 and 16.")
    except Error as err:
        print("\nDatabase connection error:", err)
        print("Check that MySQL is running and your .env settings are correct.")
    finally:
        current_user = None

if __name__ == "__main__":
    main()
