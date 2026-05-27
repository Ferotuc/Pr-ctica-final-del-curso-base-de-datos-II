CREATE TABLE IF NOT EXISTS demo_orders (
  id SERIAL PRIMARY KEY,
  customer_id INT NOT NULL,
  status VARCHAR(40) NOT NULL,
  amount NUMERIC(12, 2) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO demo_orders (customer_id, status, amount)
SELECT
  (random() * 500)::INT,
  CASE WHEN random() > 0.7 THEN 'PENDING' ELSE 'PAID' END,
  round((random() * 1000)::numeric, 2)
FROM generate_series(1, 2500);

CREATE INDEX IF NOT EXISTS idx_demo_orders_customer_status ON demo_orders(customer_id, status);
