-- ============================================================
-- Daily Work Management System - Full Database Schema
-- ============================================================
-- Run this script to create/recreate the database structure.
-- NOTE: Your existing data is preserved; the app.py auto-migrates
-- missing columns on startup.
-- ============================================================

CREATE DATABASE IF NOT EXISTS dailyworkdb;
USE dailyworkdb;

-- ── Companies ──
CREATE TABLE IF NOT EXISTS companies (
    CompanyID INT AUTO_INCREMENT PRIMARY KEY,
    CompanyName VARCHAR(200) NOT NULL,
    Phone VARCHAR(50),
    Email VARCHAR(100),
    Address TEXT,
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── Status ──
CREATE TABLE IF NOT EXISTS status (
    StatusID INT AUTO_INCREMENT PRIMARY KEY,
    StatusName VARCHAR(50) NOT NULL
);

-- ── Users ──
CREATE TABLE IF NOT EXISTS users (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    Username VARCHAR(50) NOT NULL UNIQUE,
    PasswordHash VARCHAR(255) NOT NULL,
    FullName VARCHAR(100),
    Email VARCHAR(100),
    Role VARCHAR(20) DEFAULT 'user',
    IsActive TINYINT(1) DEFAULT 1,
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── Tickets ──
CREATE TABLE IF NOT EXISTS tickets (
    TicketID INT AUTO_INCREMENT PRIMARY KEY,
    TicketDate DATE NOT NULL,
    CompanyID INT NOT NULL,
    StatusID INT,
    TaskDescription TEXT,
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (CompanyID) REFERENCES companies(CompanyID) ON DELETE CASCADE,
    FOREIGN KEY (StatusID) REFERENCES status(StatusID) ON DELETE SET NULL
);

-- ── Projects ──
CREATE TABLE IF NOT EXISTS projects (
    ProjectID INT AUTO_INCREMENT PRIMARY KEY,
    ProjectDate DATE NOT NULL,
    CompanyID INT NOT NULL,
    StatusID INT,
    ProjectDescription TEXT,
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (CompanyID) REFERENCES companies(CompanyID) ON DELETE CASCADE,
    FOREIGN KEY (StatusID) REFERENCES status(StatusID) ON DELETE SET NULL
);

-- ── Meetings ──
CREATE TABLE IF NOT EXISTS meetings (
    MeetingID INT AUTO_INCREMENT PRIMARY KEY,
    MeetingDate DATE NOT NULL,
    CompanyID INT NOT NULL,
    StatusID INT,
    MeetingIssue TEXT,
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (CompanyID) REFERENCES companies(CompanyID) ON DELETE CASCADE,
    FOREIGN KEY (StatusID) REFERENCES status(StatusID) ON DELETE SET NULL
);

-- ── Renewals ──
CREATE TABLE IF NOT EXISTS renewals (
    RenewalID INT AUTO_INCREMENT PRIMARY KEY,
    RenewalDate DATE NOT NULL,
    CompanyID INT NOT NULL,
    StatusID INT,
    Notes TEXT,
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (CompanyID) REFERENCES companies(CompanyID) ON DELETE CASCADE,
    FOREIGN KEY (StatusID) REFERENCES status(StatusID) ON DELETE SET NULL
);

-- ── Notifications ──
CREATE TABLE IF NOT EXISTS notifications (
    NotificationID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    Message TEXT NOT NULL,
    Link VARCHAR(255),
    IsRead TINYINT(1) DEFAULT 0,
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES users(UserID) ON DELETE CASCADE
);

-- ── Default Data ──
INSERT IGNORE INTO status (StatusName) VALUES
    ('Open'),
    ('In Progress'),
    ('Completed'),
    ('On Hold');

-- Default admin user (password: admin123)
-- NOTE: The app auto-creates this if missing. Uncomment to force:
-- INSERT IGNORE INTO users (Username, PasswordHash, FullName, Email, Role)
-- VALUES ('admin', '<hash>', 'Administrator', 'admin@example.com', 'admin');
