-- ============================================================
--  PIZZERÍA – Respaldo de base de datos (MySQL)
--  Generado para: examePizzas
--  Fecha: 2026-03-13
-- ============================================================

-- Crear y usar la base de datos
CREATE DATABASE IF NOT EXISTS pizzeria
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE pizzeria;

-- ──────────────────────────────────────────────────────────────
-- Tabla: clientes
-- ──────────────────────────────────────────────────────────────
DROP TABLE IF EXISTS detalle_pedido;
DROP TABLE IF EXISTS pedidos;
DROP TABLE IF EXISTS pizzas;
DROP TABLE IF EXISTS clientes;

CREATE TABLE clientes (
  id_cliente  INT          NOT NULL AUTO_INCREMENT,
  nombre      VARCHAR(100) NOT NULL,
  direccion   VARCHAR(200) NOT NULL,
  telefono    VARCHAR(20)  NOT NULL,
  PRIMARY KEY (id_cliente)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ──────────────────────────────────────────────────────────────
-- Tabla: pizzas
-- ──────────────────────────────────────────────────────────────
CREATE TABLE pizzas (
  id_pizza    INT           NOT NULL AUTO_INCREMENT,
  tamano      VARCHAR(20)   NOT NULL,
  ingredientes VARCHAR(200) NOT NULL,
  precio      DECIMAL(8,2)  NOT NULL,
  PRIMARY KEY (id_pizza)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ──────────────────────────────────────────────────────────────
-- Tabla: pedidos
-- ──────────────────────────────────────────────────────────────
CREATE TABLE pedidos (
  id_pedido  INT          NOT NULL AUTO_INCREMENT,
  id_cliente INT          NOT NULL,
  fecha      DATE         NOT NULL,
  total      DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (id_pedido),
  CONSTRAINT fk_pedido_cliente
    FOREIGN KEY (id_cliente) REFERENCES clientes (id_cliente)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ──────────────────────────────────────────────────────────────
-- Tabla: detalle_pedido
-- ──────────────────────────────────────────────────────────────
CREATE TABLE detalle_pedido (
  id_detalle INT           NOT NULL AUTO_INCREMENT,
  id_pedido  INT           NOT NULL,
  id_pizza   INT           NOT NULL,
  cantidad   INT           NOT NULL,
  subtotal   DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (id_detalle),
  CONSTRAINT fk_detalle_pedido
    FOREIGN KEY (id_pedido) REFERENCES pedidos (id_pedido)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_detalle_pizza
    FOREIGN KEY (id_pizza)  REFERENCES pizzas (id_pizza)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ──────────────────────────────────────────────────────────────
-- Datos de ejemplo
-- ──────────────────────────────────────────────────────────────

-- Clientes
INSERT INTO clientes (nombre, direccion, telefono) VALUES
  ('Mario Juárez',  'Av. Constitución 45, Col. Centro', '4421112233'),
  ('Laura Sánchez', 'Calle Morelos 12, Col. Reforma',   '4429988776'),
  ('Juan Ramírez',  'Blvd. Aeropuerto 300, Col. Norte', '4425544332');

-- Pizzas
INSERT INTO pizzas (tamano, ingredientes, precio) VALUES
  ('Grande',  'Jamon, Pina',       130.00),
  ('Mediana', 'Champinones',        90.00),
  ('Chica',   'Sin extras',         40.00),
  ('Grande',  'Jamon, Champinones', 130.00);

-- Pedidos
INSERT INTO pedidos (id_cliente, fecha, total) VALUES
  (1, '2026-03-10', 550.00),
  (2, '2026-03-10', 180.00),
  (3, '2026-03-11', 260.00);

-- Detalles
INSERT INTO detalle_pedido (id_pedido, id_pizza, cantidad, subtotal) VALUES
  (1, 1, 3, 390.00),
  (1, 3, 4, 160.00),
  (2, 2, 2, 180.00),
  (3, 4, 2, 260.00);
