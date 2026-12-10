-- Copy this file to create_user.local.sql and set a private password.
-- The application account is only allowed to read and save expenses.
CREATE USER IF NOT EXISTS 'expense_tracker_app'@'localhost'
    IDENTIFIED BY 'CHANGE_ME_APP_PASSWORD';

GRANT SELECT, INSERT, UPDATE ON `expense\_tracker`.*
    TO 'expense_tracker_app'@'localhost';
