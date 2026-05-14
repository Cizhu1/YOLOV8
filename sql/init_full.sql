CREATE DATABASE IF NOT EXISTS mask_detection_system DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE mask_detection_system;

CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nickname VARCHAR(50) DEFAULT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS detection_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT DEFAULT NULL,
    original_name VARCHAR(255) NOT NULL,
    source_path VARCHAR(500) NOT NULL,
    result_path VARCHAR(500) NOT NULL,
    file_type VARCHAR(20) NOT NULL DEFAULT 'image',
    total_count INT NOT NULL DEFAULT 0,
    correct_count INT NOT NULL DEFAULT 0,
    no_mask_count INT NOT NULL DEFAULT 0,
    improper_count INT NOT NULL DEFAULT 0,
    unknown_count INT NOT NULL DEFAULT 0,
    inference_time FLOAT NOT NULL DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_detection_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS alert_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    record_id INT DEFAULT NULL,
    alert_type VARCHAR(50) NOT NULL,
    alert_level VARCHAR(20) NOT NULL DEFAULT 'warning',
    message VARCHAR(255) NOT NULL,
    snapshot_path VARCHAR(500) DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_alert_record FOREIGN KEY (record_id) REFERENCES detection_records(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS assistant_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT DEFAULT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_assistant_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS system_settings (
    id INT PRIMARY KEY AUTO_INCREMENT,
    setting_key VARCHAR(100) NOT NULL UNIQUE,
    setting_value VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

INSERT INTO users (username, password_hash, nickname, role)
SELECT 'admin', 'scrypt:32768:8:1$9MoTHTJ6l4V5ySJn$af8f3b6b8c422f0ec1ca7e94f1476e63218b8ba9dcf4be5851f125c60ae0b6f54597a920bc9e2dfe3ca6aecc78696cc355bae8612ec5dff111c798377d43c413', '系统管理员', 'admin'
WHERE NOT EXISTS (SELECT 1 FROM users WHERE username='admin');
