-- Customer name with order, product, quantity, unit price, and line total
SELECT
    c.first_name || ' ' || c.last_name AS customer_name,
    o.order_id,
    p.name AS product_name,
    oi.quantity,
    oi.unit_price,
    oi.line_total
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
JOIN products p ON oi.product_id = p.product_id
ORDER BY c.last_name, c.first_name, o.order_id;

-- Total spend per customer across all orders
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    SUM(o.total_amount) AS total_spent
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.first_name, c.last_name
ORDER BY total_spent DESC;

-- Orders with their payment details
SELECT
    o.order_id,
    o.order_date,
    o.status AS order_status,
    o.total_amount,
    pmt.payment_id,
    pmt.payment_date,
    pmt.payment_method,
    pmt.amount AS payment_amount,
    pmt.status AS payment_status
FROM orders o
LEFT JOIN payments pmt ON o.order_id = pmt.order_id
ORDER BY o.order_id;
