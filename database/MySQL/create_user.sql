-- Create the expense tracker user
CREATE USER IF NOT EXISTS 'expense_tracker_user'@'localhost'
IDENTIFIED BY 'PASSWORD';

-- Give the user permission to access expenses
GRANT SELECT, INSERT, UPDATE ON `expense\_tracker`.*
TO 'expense_tracker_user'@'localhost';
