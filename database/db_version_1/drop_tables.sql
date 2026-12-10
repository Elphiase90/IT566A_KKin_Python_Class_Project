USE expense_tracker;

-- Drop the child table first because it uses the category ID.
DROP TABLE IF EXISTS expenses;
DROP TABLE IF EXISTS categories;
