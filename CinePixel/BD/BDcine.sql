CREATE DATABASE cine;
USE cine;
CREATE TABLE clientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL UNIQUE,
    contraseña VARCHAR(100) NOT NULL,

    dni VARCHAR(20) NOT NULL,
    telefono VARCHAR(20),

    direccion VARCHAR(150),
    ciudad VARCHAR(100),
    provincia VARCHAR(100),
    codigo_postal VARCHAR(10),

    tarjeta VARCHAR(50),
    ultima_compra INT
);
CREATE TABLE administradores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(50) NOT NULL,
    contraseña VARCHAR(100) NOT NULL
);

CREATE TABLE peliculas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    descripcion TEXT,
    genero VARCHAR(50),
    duracion INT,
    poster VARCHAR(255)
);
CREATE TABLE funciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pelicula_id INT,
    fecha DATE,
    horario TIME,
    FOREIGN KEY (pelicula_id) REFERENCES peliculas(id)
);
CREATE TABLE boletos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_id INT,
    funcion_id INT,
    fecha_compra DATETIME,

    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    FOREIGN KEY (funcion_id) REFERENCES funciones(id)
);

ALTER TABLE peliculas
ADD formato VARCHAR(10),
ADD idioma VARCHAR(20);

INSERT INTO peliculas 
(titulo, descripcion, genero, duracion, poster, formato, idioma) VALUES
(
'EL GUARDIÁN ÚLTIMO REFUGIO',
'Cuando un hombre que ha elegido el aislamiento salva a una niña de una tormenta mortal, ambos quedan atrapados en una lucha por sobrevivir.',
'Acción, Thriller',
107,
'guardian.jpg',
'2D',
'Subtitulada'
),
(
'Drácula: Una historia de amor',
'Cuenta la historia del príncipe Vlad, quien pierde a su esposa en una tragedia y renuncia a Dios, convirtiéndose en el vampiro Drácula. Durante siglos busca reencontrarse con el alma de su amada cuando cree verla reencarnada en una mujer llamada Mina.',
'Fantasía, Terror',
129,
'dracula.jpg',
'2D',
'Subtitulada'
),
(
'EPiC: Elvis Presley en concierto',
'Un documental que muestra actuaciones históricas de Elvis Presley combinadas con material restaurado y entrevistas, celebrando la carrera y el legado del Rey del Rock.',
'Documental, Musical',
105,
'epic-elvis-presley-in-concert.jpg',
'2D',
'Subtitulada'
),
(
'Parque Lezama',
'La película narra la amistad entre dos hombres mayores que se conocen en un banco de una plaza. A lo largo de sus encuentros comparten historias, discusiones y reflexiones sobre la vida, la política y el paso del tiempo.',
'Comedia dramática',
110,
'parquelezama.png',
'2D',
'Doblada'
),
(
'Risa y la cabina del viento',
'Risa es una niña que descubre una misteriosa cabina telefónica que le permite hablar con los muertos. A través de esas conversaciones intenta reencontrarse con su padre fallecido y comprender el mundo que la rodea.',
'Drama, Fantasía',
102,
'risasyviento.jpg',
'3D',
'Subtitulada'
),
(
'The Bride!',
'Inspirada en el universo de Frankenstein, la historia sigue a una mujer creada artificialmente que busca encontrar su identidad y su lugar en el mundo mientras enfrenta las consecuencias de su existencia.',
'Romance, Ciencia ficción',
118,
'The_Bride.jpg',
'3D',
'Subtitulada'
);
INSERT INTO funciones (pelicula_id, fecha, horario) VALUES
-- Película 1 (EL GUARDIÁN)
(1, '2026-03-20', '18:00:00'),
(1, '2026-03-20', '21:00:00'),
(1, '2026-03-21', '19:30:00'),
-- Película 2 (DRACULA)
(2, '2026-03-20', '17:30:00'),
(2, '2026-03-20', '22:00:00'),
(2, '2026-03-21', '20:00:00'),
-- Película 3 (ELVIS)
(3, '2026-03-20', '16:00:00'),
(3, '2026-03-21', '18:30:00'),
(3, '2026-03-21', '21:30:00'),
-- Película 4 (PARQUE LEZAMA)
(4, '2026-03-20', '15:45:00'),
(4, '2026-03-21', '19:00:00'),
(4, '2026-03-22', '20:30:00'),
-- Película 5 (RISA Y LA CABINA DEL VIENTO)
(5, '2026-03-20', '17:00:00'),
(5, '2026-03-21', '19:15:00'),
(5, '2026-03-22', '21:00:00'),
-- Película 6 (THE BRIDE)
(6, '2026-03-20', '18:45:00'),
(6, '2026-03-21', '20:45:00'),
(6, '2026-03-22', '22:15:00');

INSERT INTO clientes 
(email, contraseña, dni, telefono, direccion, ciudad, provincia, codigo_postal, tarjeta) 
VALUES
(
'agustina@email.com',
'1234',
'40111222',
'2235551111',
'Av Colon 1234',
'Mar del Plata',
'Buenos Aires',
'7600',
'4532-8899-2211-7788'
),

(
'juan@email.com',
'abcd',
'38999888',
'2235552222',
'San Martin 555',
'Miramar',
'Buenos Aires',
'7607',
'5123-4477-9999-1111'
),

(
'maria@email.com',
'pass123',
'41234567',
'2235553333',
'Luro 800',
'Bahia Blanca',
'Buenos Aires',
'8000',
'4111-2222-3333-4444'
);

INSERT INTO administradores (usuario, contraseña) VALUES
('admin@gmail.com', 'admin123'),
('gestor_cine@gmail.com', 'cine2025');
INSERT INTO boletos (cliente_id, funcion_id, fecha_compra) VALUES
(1, 1, '2025-12-10 20:15:00'),
(2, 2, '2026-01-03 18:30:00'),
(3, 3, '2026-02-20 21:00:00'),
(1, 4, '2026-03-10 19:45:00'),
(2, 5, '2026-03-12 22:10:00'),
(3, 6, '2026-03-13 17:20:00');



