-- TriDB Task Engine - PostgreSQL init script
-- Usage:
--   psql -U postgres -f database/postgres/init_postgres.sql

CREATE DATABASE multi_db_task;

\c multi_db_task;

DROP TABLE IF EXISTS tasks;

CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO tasks (title, description, status, created_at) VALUES
('Build Flask API', 'Implement core RESTful endpoints', 'done', CURRENT_TIMESTAMP - INTERVAL '5 days'),
('Setup PostgreSQL schema', 'Create tasks table and verify constraints', 'done', CURRENT_TIMESTAMP - INTERVAL '4 days'),
('Connect MongoDB repository', 'Implement Mongo repository pattern adapter', 'pending', CURRENT_TIMESTAMP - INTERVAL '3 days'),
('Create Vue dashboard', 'Build task list and create/edit modal', 'done', CURRENT_TIMESTAMP - INTERVAL '2 days'),
('Add DB switch selector', 'Support maria/postgres/mongo from UI', 'pending', CURRENT_TIMESTAMP - INTERVAL '1 days');
