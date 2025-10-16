#!/usr/bin/env python3
import sqlite3

def init_database():
    conn = sqlite3.connect('tienda.db')
    cursor = conn.cursor()
    
    # Crear tabla de usuarios
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            contraseña TEXT NOT NULL,
            nacimiento TEXT,
            genero TEXT,
            telefono TEXT
        )
    ''')
    
    # Crear tabla de productos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            categoria TEXT,
            descripcion TEXT,
            imagen TEXT
        )
    ''')
    
    # Crear tabla de carrito
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS carrito (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            producto_id INTEGER,
            cantidad INTEGER DEFAULT 1,
            FOREIGN KEY (usuario_id) REFERENCES usuario (id),
            FOREIGN KEY (producto_id) REFERENCES productos (id)
        )
    ''')
    
    # Crear tabla de compras
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS compras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            fecha TEXT,
            total REAL,
            FOREIGN KEY (usuario_id) REFERENCES usuario (id)
        )
    ''')
    
    # Crear tabla de detalles de compras
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS compras_detalle (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            compra_id INTEGER,
            producto_id INTEGER,
            cantidad INTEGER,
            precio_unitario REAL,
            FOREIGN KEY (compra_id) REFERENCES compras (id),
            FOREIGN KEY (producto_id) REFERENCES productos (id)
        )
    ''')
    
    # Insertar usuario administrador por defecto
    cursor.execute('''
        INSERT OR IGNORE INTO usuario (nombre, apellido, email, contraseña, genero)
        VALUES ('Admin', 'Sistema', 'admin@admin.com', 'admin123', 'Otro')
    ''')
    
    # Insertar algunos productos de ejemplo
    productos_ejemplo = [
        ('Camiseta Básica', 25.99, 'Ropa', 'Camiseta de algodón 100%', 'camiseta.jpg'),
        ('Pantalón Jeans', 49.99, 'Ropa', 'Pantalón denim clásico', 'pantalon.jpg'),
        ('Zapatillas Deportivas', 79.99, 'Calzado', 'Zapatillas para running', 'zapatillas.jpg'),
        ('Chaqueta de Cuero', 129.99, 'Ropa', 'Chaqueta de cuero genuino', 'chaqueta.jpg')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO productos (nombre, precio, categoria, descripcion, imagen)
        VALUES (?, ?, ?, ?, ?)
    ''', productos_ejemplo)
    
    conn.commit()
    conn.close()
    
    print("✅ Base de datos inicializada correctamente")
    print("👤 Usuario admin creado: admin@admin.com / admin123")
    print("📦 Productos de ejemplo agregados")

if __name__ == "__main__":
    init_database()