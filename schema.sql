-- Expense Tracker database. Run:  python setup_db.py   (or run this file in MySQL Workbench)
CREATE DATABASE IF NOT EXISTS expense_tracker;
USE expense_tracker;

-- Table 1: Users
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    email   VARCHAR(150) NOT NULL UNIQUE
);

-- Table 2: Categories (type is either 'Income' or 'Expense')
CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(80) NOT NULL,
    type        VARCHAR(10) NOT NULL,
    UNIQUE KEY unique_category (name, type)
);

-- Table 3: Income
CREATE TABLE IF NOT EXISTS income (
    income_id   INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    category_id INT NOT NULL,
    amount      DECIMAL(12,2) NOT NULL,
    description VARCHAR(255),
    income_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- Table 4: Expenses
CREATE TABLE IF NOT EXISTS expenses (
    expense_id   INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    category_id  INT NOT NULL,
    amount       DECIMAL(12,2) NOT NULL,
    description  VARCHAR(255),
    expense_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- Starter category names only (no transactions are inserted)
INSERT IGNORE INTO categories (name, type) VALUES
 ('Salary','Income'), ('Freelance','Income'), ('Business','Income'), ('Other Income','Income'),
 ('Food','Expense'), ('Rent','Expense'), ('Transport','Expense'), ('Bills','Expense'),
 ('Shopping','Expense'), ('Health','Expense'), ('Education','Expense'),
 ('Entertainment','Expense'), ('Other Expense','Expense');
