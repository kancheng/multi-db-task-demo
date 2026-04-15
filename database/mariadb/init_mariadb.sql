-- TriDB Task Engine - MariaDB init script
-- Usage:
--   mysql -u root -p < database/mariadb/init_mariadb.sql

CREATE DATABASE IF NOT EXISTS multi_db_task
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE multi_db_task;

DROP TABLE IF EXISTS tasks;

CREATE TABLE tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO tasks (title, description, status, created_at) VALUES
('Build Flask API', 'Implement core RESTful endpoints', 'done', NOW() - INTERVAL 5 DAY),
('Setup MariaDB schema', 'Create tasks table and test CRUD flow', 'done', NOW() - INTERVAL 4 DAY),
('Connect MongoDB repository', 'Implement Mongo repository pattern adapter', 'pending', NOW() - INTERVAL 3 DAY),
('Create Vue dashboard', 'Build task list and create/edit modal', 'done', NOW() - INTERVAL 2 DAY),
('Add DB switch selector', 'Support maria/postgres/mongo from UI', 'pending', NOW() - INTERVAL 1 DAY);
