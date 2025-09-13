-- -------------------------------
-- DSA Tracker Database Setup
-- -------------------------------

-- Create database
CREATE DATABASE IF NOT EXISTS dsa_tracker;
USE dsa_tracker;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

-- Problems table
CREATE TABLE IF NOT EXISTS problems (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    topic VARCHAR(100),
    difficulty ENUM('Easy','Medium','Hard') DEFAULT 'Easy',
    status ENUM('Not Started','In Progress','Done') DEFAULT 'Not Started',
    link VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Notes table
CREATE TABLE IF NOT EXISTS notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    problem_id INT NOT NULL,
    note TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (problem_id) REFERENCES problems(id)
);
