
-- Orders DB for Agentic RAG
CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    distributor_name VARCHAR(100),
    current_delivery_date DATE,
    requested_delivery_date DATE NULL,
    order_status VARCHAR(30),
    is_locked BIT
);

CREATE TABLE audit_log (
    audit_id INT PRIMARY KEY IDENTITY(1,1),
    order_id INT,
    action_taken VARCHAR(50),
    action_status VARCHAR(30),
    reason VARCHAR(255),
    action_time DATETIME DEFAULT GETDATE()
);

INSERT INTO orders (
    order_id,
    distributor_name,
    current_delivery_date,
    requested_delivery_date,
    order_status,
    is_locked
)
VALUES
(1001, 'Alpha Distributors', '2026-04-20', NULL, 'Scheduled', 0),
(1002, 'Beta Supplies', '2026-04-22', NULL, 'Scheduled', 0),
(1003, 'Gamma Wholesale', '2026-04-18', NULL, 'In Transit', 0),
(1004, 'Delta Electronics', '2026-04-15', NULL, 'Delivered', 0),
(1005, 'Prime Retail Distribution', '2026-04-25', NULL, 'Scheduled', 1),
(1006, 'NorthStar Distributors', '2026-04-28', NULL, 'Cancelled', 0),
(1007, 'Sunrise Trade Partners', '2026-05-02', NULL, 'Scheduled', 0),
(1008, 'Metro Channel Supply', '2026-05-05', NULL, 'Scheduled', 0);


UPDATE orders
SET requested_delivery_date = '2026-04-24'
WHERE order_id = 1001;


SELECT * FROM orders;

SELECT * FROM audit_log;

CREATE TABLE audit_log (
    audit_id INT PRIMARY KEY IDENTITY(1,1),
    order_id INT,
    action_taken VARCHAR(100),
    action_status VARCHAR(30),
    reason VARCHAR(255),
    action_time DATETIME DEFAULT GETDATE()
);