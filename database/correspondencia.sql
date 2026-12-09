-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 09-12-2026 a las 02:51:18
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `correspondencia`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `derivacion`
--

CREATE TABLE `derivacion` (
  `id_derivacion` int(11) NOT NULL,
  `id_documento` int(11) NOT NULL,
  `id_unidad_origen` int(11) NOT NULL,
  `id_unidad_destino` int(11) NOT NULL,
  `id_responsable_destino` int(11) NOT NULL,
  `fecha_derivacion` date NOT NULL,
  `observacion` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `derivacion`
--

INSERT INTO `derivacion` (`id_derivacion`, `id_documento`, `id_unidad_origen`, `id_unidad_destino`, `id_responsable_destino`, `fecha_derivacion`, `observacion`) VALUES
(1, 1, 2, 3, 3, '2026-11-05', 'Corresponde a Administración'),
(2, 2, 1, 4, 4, '2026-11-06', 'Requiere criterio legal'),
(3, 3, 1, 2, 2, '2026-11-11', 'Para conocimiento y firma'),
(4, 5, 1, 2, 2, '2026-11-16', 'Emisión de certificado'),
(5, 6, 1, 3, 3, '2026-11-19', 'Preparar documentación');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `documento`
--

CREATE TABLE `documento` (
  `id_documento` int(11) NOT NULL,
  `codigo` varchar(20) NOT NULL,
  `remitente` varchar(150) NOT NULL,
  `asunto` varchar(255) NOT NULL,
  `fecha_recepcion` date NOT NULL,
  `estado` varchar(15) NOT NULL DEFAULT 'recibido' CHECK (`estado` in ('recibido','derivado','en_atencion','finalizado')),
  `fecha_finalizacion` date DEFAULT NULL,
  `id_unidad_actual` int(11) NOT NULL,
  `id_responsable_actual` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `documento`
--

INSERT INTO `documento` (`id_documento`, `codigo`, `remitente`, `asunto`, `fecha_recepcion`, `estado`, `fecha_finalizacion`, `id_unidad_actual`, `id_responsable_actual`) VALUES
(1, 'COR-2026-001', 'Ministerio de Educación', 'Solicitud de informe anual', '2026-11-03', 'finalizado', '2026-11-10', 3, 3),
(2, 'COR-2026-002', 'Juan Pérez Mamani', 'Reclamo por trámite demorado', '2026-11-05', 'en_atencion', NULL, 4, 4),
(3, 'COR-2026-003', 'Gobierno Municipal de La Paz', 'Invitación a convenio interinstitucional', '2026-11-10', 'derivado', NULL, 2, 2),
(4, 'COR-2026-004', 'Empresa Andina S.R.L.', 'Cotización de equipos', '2026-11-12', 'recibido', NULL, 1, 1),
(5, 'COR-2026-005', 'Carla Mendoza', 'Solicitud de certificación', '2026-11-15', 'finalizado', '2026-11-18', 2, 2),
(6, 'COR-2026-006', 'Contraloría General', 'Requerimiento de documentación', '2026-11-18', 'en_atencion', NULL, 3, 3);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `unidad`
--

CREATE TABLE `unidad` (
  `id_unidad` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `sigla` varchar(10) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `unidad`
--

INSERT INTO `unidad` (`id_unidad`, `nombre`, `sigla`) VALUES
(1, 'Mesa de Partes', 'MP'),
(2, 'Secretaría General', 'SG'),
(3, 'Dirección Administrativa', 'DA'),
(4, 'Asesoría Legal', 'AL');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuario`
--

CREATE TABLE `usuario` (
  `id_usuario` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `id_unidad` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuario`
--

INSERT INTO `usuario` (`id_usuario`, `nombre`, `email`, `password_hash`, `id_unidad`) VALUES
(1, 'Ana Quispe', 'ana@inst.bo', 'hash_demo_1', 1),
(2, 'Luis Condori', 'luis@inst.bo', 'hash_demo_2', 2),
(3, 'María Flores', 'maria@inst.bo', 'hash_demo_3', 3),
(4, 'Jorge Rojas', 'jorge@inst.bo', 'hash_demo_4', 4);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `derivacion`
--
ALTER TABLE `derivacion`
  ADD PRIMARY KEY (`id_derivacion`),
  ADD KEY `id_documento` (`id_documento`),
  ADD KEY `id_unidad_origen` (`id_unidad_origen`),
  ADD KEY `id_unidad_destino` (`id_unidad_destino`),
  ADD KEY `id_responsable_destino` (`id_responsable_destino`);

--
-- Indices de la tabla `documento`
--
ALTER TABLE `documento`
  ADD PRIMARY KEY (`id_documento`),
  ADD UNIQUE KEY `codigo` (`codigo`),
  ADD KEY `id_unidad_actual` (`id_unidad_actual`),
  ADD KEY `id_responsable_actual` (`id_responsable_actual`);

--
-- Indices de la tabla `unidad`
--
ALTER TABLE `unidad`
  ADD PRIMARY KEY (`id_unidad`),
  ADD UNIQUE KEY `nombre` (`nombre`);

--
-- Indices de la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD PRIMARY KEY (`id_usuario`),
  ADD UNIQUE KEY `email` (`email`),
  ADD KEY `id_unidad` (`id_unidad`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `derivacion`
--
ALTER TABLE `derivacion`
  MODIFY `id_derivacion` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `documento`
--
ALTER TABLE `documento`
  MODIFY `id_documento` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `unidad`
--
ALTER TABLE `unidad`
  MODIFY `id_unidad` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `usuario`
--
ALTER TABLE `usuario`
  MODIFY `id_usuario` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `derivacion`
--
ALTER TABLE `derivacion`
  ADD CONSTRAINT `derivacion_ibfk_1` FOREIGN KEY (`id_documento`) REFERENCES `documento` (`id_documento`),
  ADD CONSTRAINT `derivacion_ibfk_2` FOREIGN KEY (`id_unidad_origen`) REFERENCES `unidad` (`id_unidad`),
  ADD CONSTRAINT `derivacion_ibfk_3` FOREIGN KEY (`id_unidad_destino`) REFERENCES `unidad` (`id_unidad`),
  ADD CONSTRAINT `derivacion_ibfk_4` FOREIGN KEY (`id_responsable_destino`) REFERENCES `usuario` (`id_usuario`);

--
-- Filtros para la tabla `documento`
--
ALTER TABLE `documento`
  ADD CONSTRAINT `documento_ibfk_1` FOREIGN KEY (`id_unidad_actual`) REFERENCES `unidad` (`id_unidad`),
  ADD CONSTRAINT `documento_ibfk_2` FOREIGN KEY (`id_responsable_actual`) REFERENCES `usuario` (`id_usuario`);

--
-- Filtros para la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD CONSTRAINT `usuario_ibfk_1` FOREIGN KEY (`id_unidad`) REFERENCES `unidad` (`id_unidad`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
