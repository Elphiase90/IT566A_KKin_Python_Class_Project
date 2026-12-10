-- Copy this file to create_user.local.sql and set a private password.
-- The application account is only allowed to read and save expenses.
CREATE USER IF NOT EXISTS 'root'@'localhost'
    IDENTIFIED BY 'PASSWORD';

GRANT SELECT, INSERT, UPDATE ON `expense\_tracker`.*
    TO 'root'@'localhost';
