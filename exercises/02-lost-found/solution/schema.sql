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
