CREATE DATABASE IF NOT EXISTS spa_enhanced_db;
USE spa_enhanced_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash CHAR(64) NOT NULL,
    role ENUM('admin', 'faculty', 'student') NOT NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    department VARCHAR(120) NOT NULL,
    marks DECIMAL(5,2) NOT NULL DEFAULT 0,
    user_id INT NULL,
    enrolled_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_students_user FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE SET NULL ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    action VARCHAR(120) NOT NULL,
    details TEXT NULL,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE SET NULL ON UPDATE CASCADE
);

-- Password for all seeded users: 12345
-- SHA256('12345') = 5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5
INSERT INTO users (username, password_hash, role, is_active)
VALUES
    ('admin', '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'admin', 1),
    ('faculty', '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'faculty', 1),
    ('student1', '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'student', 1),
    ('student2', '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'student', 1)
ON DUPLICATE KEY UPDATE
    password_hash = VALUES(password_hash),
    role = VALUES(role),
    is_active = VALUES(is_active);

INSERT INTO students (name, department, marks, user_id)
SELECT 'Aarav Patel', 'Computer Science', 92.5, u.id
FROM users u
WHERE u.username = 'student1'
  AND NOT EXISTS (SELECT 1 FROM students s WHERE s.user_id = u.id);

INSERT INTO students (name, department, marks, user_id)
SELECT 'Ishita Rao', 'Electronics', 85.0, u.id
FROM users u
WHERE u.username = 'student2'
  AND NOT EXISTS (SELECT 1 FROM students s WHERE s.user_id = u.id);

INSERT INTO students (name, department, marks)
SELECT 'Rohan Das', 'Mechanical', 78.0
WHERE NOT EXISTS (SELECT 1 FROM students WHERE name='Rohan Das' AND department='Mechanical');

INSERT INTO students (name, department, marks)
SELECT 'Neha Kapoor', 'Computer Science', 88.0
WHERE NOT EXISTS (SELECT 1 FROM students WHERE name='Neha Kapoor' AND department='Computer Science');
ALTER TABLE students
ADD COLUMN IF NOT EXISTS subject VARCHAR(50) NOT NULL DEFAULT 'DBMS' AFTER department;

-- Existing seed rows with subjects
UPDATE students SET subject='Maths' WHERE name='Aarav Patel' AND (subject IS NULL OR subject='DBMS');
UPDATE students SET subject='DBMS' WHERE name='Ishita Rao' AND (subject IS NULL OR subject='DBMS');
UPDATE students SET subject='DS' WHERE name='Rohan Das' AND (subject IS NULL OR subject='DBMS');
UPDATE students SET subject='DS' WHERE name='Neha Kapoor' AND (subject IS NULL OR subject='DBMS');
