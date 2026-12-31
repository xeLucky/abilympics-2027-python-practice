CREATE DATABASE IF NOT EXISTS practice_lost_found CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE practice_lost_found;

CREATE TABLE IF NOT EXISTS venues (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(60) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS lost_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(80) NOT NULL,
    venue_id INT NOT NULL,
    found_on DATE NOT NULL,
    status VARCHAR(10) NOT NULL CHECK (status IN ('보관 중', '반환 완료')),
    FOREIGN KEY (venue_id) REFERENCES venues (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(24) NOT NULL UNIQUE,
    display_name VARCHAR(30) NOT NULL,
    salt CHAR(32) NOT NULL,
    password_hash CHAR(64) NOT NULL
) ENGINE=InnoDB;

ALTER TABLE lost_items ADD COLUMN IF NOT EXISTS registered_by INT NULL REFERENCES members(id);