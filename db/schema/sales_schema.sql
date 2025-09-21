CREATE TABLE sales (
    id INTEGER PRIMARY KEY,
    customer_id VARCHAR(10),
    product VARCHAR(30),
    category VARCHAR(30),
    quantity INTEGER,
    price FLOAT,
    date_ DATE
);