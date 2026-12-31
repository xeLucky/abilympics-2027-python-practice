CREATE DATABASE IF NOT EXISTS attempt_equipment
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE attempt_equipment;

CREATE TABLE IF NOT EXISTS equipment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(12) NOT NULL UNIQUE,
    name VARCHAR(60) NOT NULL,
    category VARCHAR(4) NOT NULL CHECK (category IN ('전산', '공구', '기타')),
    quantity INT NOT NULL CHECK (quantity BETWEEN 0 AND 9999)
) ENGINE=InnoDB;
