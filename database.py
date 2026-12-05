"""Database setup and helpers for CineCompass.

Configure MySQL with environment variables (see .env.example).
This module never drops existing tables or stores credentials in source code.
"""
import os
import mysql.connector
from mysql.connector import Error

DB_NAME = os.getenv("CINECOMPASS_DB", "cinecompass")

def get_connection(database=DB_NAME):
    config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
    }
    if database:
        config["database"] = database
    return mysql.connector.connect(**config)

def initialize_database():
    """Create the database, tables, and starter catalogue if they do not exist."""
    server = get_connection(database=None)
    cursor = server.cursor()
    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
    finally:
        cursor.close()
        server.close()

    con = get_connection()
    cur = con.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS genres (
                genre_id INT PRIMARY KEY,
                genre_name VARCHAR(30) NOT NULL UNIQUE
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT PRIMARY KEY,
                username VARCHAR(30) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                favorite_genre VARCHAR(30) NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                movie_id INT PRIMARY KEY,
                movie_name VARCHAR(60) NOT NULL,
                genre VARCHAR(30) NOT NULL,
                mood VARCHAR(30) NOT NULL,
                release_year INT NOT NULL,
                imdb_rating DECIMAL(3,1) NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS watch_history (
                history_id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                movie_id INT NOT NULL,
                user_rating INT,
                watch_date DATE NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                fav_id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                movie_id INT NOT NULL,
                UNIQUE KEY unique_favorite (user_id, movie_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
            )
        """)

        genres = [
            (1, "Action"), (2, "Comedy"), (3, "Sci-Fi"), (4, "Drama"),
            (5, "Thriller"), (6, "Adventure"), (7, "Romance"),
            (8, "Horror"), (9, "Fantasy"), (10, "Animation")
        ]
        cur.executemany(
            "INSERT IGNORE INTO genres (genre_id, genre_name) VALUES (%s, %s)",
            genres
        )

        users = [
            (101, "Aarav", "demo1234", "Action"),
            (102, "Ananya", "demo2345", "Comedy"),
            (103, "Vihaan", "demo3456", "Sci-Fi"),
            (104, "Diya", "demo4567", "Drama"),
            (105, "Arjun", "demo5678", "Action"),
            (106, "Meera", "demo6789", "Comedy"),
            (107, "Kabir", "demo7890", "Sci-Fi"),
            (108, "Ishita", "demo8901", "Drama"),
            (109, "Rohan", "demo9012", "Action"),
            (110, "Priya", "demo0123", "Comedy"),
        ]
        cur.executemany(
            """INSERT IGNORE INTO users
               (user_id, username, password, favorite_genre)
               VALUES (%s, %s, %s, %s)""",
            users
        )

        movies = [
            (1, "Inception", "Sci-Fi", "Mind-Bending", 2010, 8.8),
            (2, "Interstellar", "Sci-Fi", "Emotional", 2014, 8.7),
            (3, "The Dark Knight", "Action", "Intense", 2008, 9.0),
            (4, "Avengers Endgame", "Action", "Epic", 2019, 8.4),
            (5, "John Wick", "Action", "Intense", 2014, 7.5),
            (6, "3 Idiots", "Comedy", "Feel-Good", 2009, 8.4),
            (7, "PK", "Comedy", "Feel-Good", 2014, 8.1),
            (8, "Dangal", "Drama", "Motivational", 2016, 8.3),
            (9, "ZNMD", "Drama", "Feel-Good", 2011, 8.2),
            (10, "Baahubali", "Action", "Epic", 2015, 8.0),
            (11, "Chhichhore", "Drama", "Motivational", 2019, 8.3),
            (12, "The Martian", "Sci-Fi", "Inspiring", 2015, 8.0),
            (13, "Shershaah", "Drama", "Patriotic", 2021, 8.4),
            (14, "Drishyam", "Thriller", "Suspense", 2015, 8.2),
            (15, "Jawan", "Action", "Mass", 2023, 7.1),
            (16, "Zootopia", "Animation", "Feel-Good", 2016, 8.0),
            (17, "Frozen", "Animation", "Happy", 2013, 7.4),
            (18, "Your Name", "Fantasy", "Romantic", 2016, 8.4),
            (19, "Titanic", "Romance", "Emotional", 1997, 7.9),
            (20, "The Conjuring", "Horror", "Scary", 2013, 7.5),
            (21, "Top Gun Maverick", "Action", "Thrilling", 2022, 8.3),
            (22, "Spider-Man No Way Home", "Action", "Exciting", 2021, 8.2),
            (23, "Inside Out", "Animation", "Emotional", 2015, 8.1),
            (24, "Lucy", "Sci-Fi", "Mind-Bending", 2014, 6.4),
            (25, "The Hangover", "Comedy", "Funny", 2009, 7.7),
        ]
        cur.executemany(
            """INSERT IGNORE INTO movies
               (movie_id, movie_name, genre, mood, release_year, imdb_rating)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            movies
        )
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        cur.close()
        con.close()
