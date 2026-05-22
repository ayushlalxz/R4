CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL CHECK(category IN ('oils', 'sattu', 'atta')),
    price REAL NOT NULL,
    image TEXT NOT NULL,
    description TEXT NOT NULL,
    weight TEXT,
    stock INTEGER DEFAULT 100
);

CREATE TABLE IF NOT EXISTS cart (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE(user_id, product_id)
);

CREATE TABLE IF NOT EXISTS addresses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    address_line1 TEXT NOT NULL,
    address_line2 TEXT,
    city TEXT NOT NULL,
    state TEXT NOT NULL,
    pincode TEXT NOT NULL,
    is_default INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    address_id INTEGER,
    total_amount REAL NOT NULL,
    delivery_charge REAL NOT NULL DEFAULT 0,
    status TEXT DEFAULT 'pending',
    payment_method TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER,
    product_name TEXT NOT NULL,
    product_price REAL NOT NULL,
    product_image TEXT,
    quantity INTEGER NOT NULL,
    subtotal REAL NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
);

INSERT INTO products (name, category, price, image, description, weight) VALUES
('Cold-Pressed Mustard Oil', 'oils', 249, 'mustard_oil.jpg', 'Traditional cold-pressed mustard oil extracted from premium quality mustard seeds. Rich in omega-3 fatty acids and antioxidants. Perfect for cooking, pickling, and skin care. Zero chemicals, zero preservatives — pure nature in every drop.', '1 Litre'),
('Virgin Coconut Oil', 'oils', 349, 'coconut_oil.jpg', 'Pure virgin coconut oil made from fresh coconuts using cold-press extraction. Retains natural aroma, nutrients, and MCTs. Ideal for cooking, hair care, and skin moisturizing. Sourced from Kerala coconut farms.', '500 ml'),
('Sesame (Til) Oil', 'oils', 299, 'sesame_oil.jpg', 'Traditional cold-pressed sesame oil with a rich, nutty flavour. Packed with vitamin E, zinc, and antioxidants. Used in Ayurvedic cooking and as a base for herbal massages. Unrefined and chemical-free.', '500 ml'),
('Groundnut Oil', 'oils', 199, 'groundnut_oil.jpg', 'Pure cold-pressed groundnut oil from locally sourced peanuts. High smoke point, ideal for deep frying and stir-fries. Light flavour, high in monounsaturated fats. Traditional wooden-press extraction method.', '1 Litre'),

-- Sample Products: Sattu
('Roasted Chana Sattu', 'sattu', 149, 'chana_sattu.jpg', 'Classic roasted Bengal gram (chana) sattu — the original power food of Bihar and Bengal. High protein, high fibre, naturally cooling. Mix with water, lemon, and salt for a refreshing summer drink, or use in litti, parathas, and ladoos.', '500 g'),
('Multi-Grain Sattu', 'sattu', 179, 'multigrain_sattu.jpg', 'A nutritious blend of roasted chana, barley, wheat, and maize. Provides sustained energy and is rich in plant protein and dietary fibre. A wholesome breakfast option and post-workout drink. No added sugar or flavours.', '500 g'),
('Barley Sattu', 'sattu', 159, 'barley_sattu.jpg', 'Stone-ground roasted barley sattu with a mild, earthy flavour. Naturally low glycaemic index — excellent for diabetics and weight watchers. Rich in beta-glucan fibre which supports heart health and digestion.', '500 g'),

-- Sample Products: Atta
('Whole Wheat Chakki Atta', 'atta', 129, 'wheat_atta.jpg', 'Stone-ground whole wheat flour (chakki atta) made from premium MP Sharbati wheat. Retains natural bran, germ, and endosperm for maximum nutrition. Makes soft, fluffy rotis with a mild sweet flavour. No bleaching agents.', '5 kg'),
('Jowar (Sorghum) Atta', 'atta', 169, 'jowar_atta.jpg', 'Gluten-free jowar flour stone-ground from white sorghum. High in protein, iron, and B vitamins. Traditional staple of Maharashtra and Karnataka. Perfect for bhakris, rotlas, and gluten-free baking. Naturally sweet and nutty.', '2 kg'),
('Bajra (Pearl Millet) Atta', 'atta', 149, 'bajra_atta.jpg', 'Coarse-ground bajra flour from pearl millet grown in Rajasthan. Warming food, ideal for winters. Excellent source of iron, calcium, and magnesium. Used for traditional bajra rotis, khichdi, and ladoos. Naturally gluten-free.', '2 kg'),
('Besan (Chickpea Flour)', 'atta', 139, 'besan.jpg', 'Premium quality besan ground from hulled split chickpeas (chana dal). Smooth, fine texture ideal for pakoras, kadhi, dhokla, and sweets. High in protein and folate. Naturally gluten-free. No additives or preservatives.', '1 kg');
