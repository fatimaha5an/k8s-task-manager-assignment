CREATE DATABASE IF NOT EXISTS taskdb;
USE taskdb;

CREATE TABLE IF NOT EXISTS tasks (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    done  TINYINT(1)   NOT NULL DEFAULT 0
);

INSERT INTO tasks (title, done) VALUES
    ('Deploy app to Kubernetes', 0),
    ('Configure Horizontal Pod Autoscaler', 0),
    ('Verify Persistent Volume Claim', 0);
