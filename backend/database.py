import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "cinebox.db"

FILAS_ASIENTO = tuple("ABCDEFGHI")
ASIENTOS_POR_FILA = 15
CAPACIDAD_MAXIMA = len(FILAS_ASIENTO) * ASIENTOS_POR_FILA  # 135

def generar_mapa_asientos(capacidad: int) -> list[str]:
    if not 1 <= capacidad <= CAPACIDAD_MAXIMA:
        raise ValueError(f"La capacidad debe estar entre 1 y {CAPACIDAD_MAXIMA}.")
    asientos: list[str] = []
    for fila in FILAS_ASIENTO:
        for num in range(1, ASIENTOS_POR_FILA + 1):
            asientos.append(f"{fila}-{num}")
            if len(asientos) == capacidad:
                return asientos
    return asientos


class Database:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                f"""
                CREATE TABLE IF NOT EXISTS peliculas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo TEXT NOT NULL UNIQUE,
                    titulo TEXT NOT NULL,
                    genero TEXT NOT NULL,
                    duracion_min INTEGER NOT NULL CHECK (duracion_min > 0),
                    estado TEXT NOT NULL CHECK (estado IN ('Activa', 'Inactiva'))
                );

                CREATE TABLE IF NOT EXISTS salas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero INTEGER NOT NULL UNIQUE,
                    nombre TEXT NOT NULL,
                    capacidad INTEGER NOT NULL CHECK (capacidad BETWEEN 1 AND {CAPACIDAD_MAXIMA}),
                    tipo_sala TEXT NOT NULL,
                    estado TEXT NOT NULL CHECK (estado IN ('Disponible', 'Ocupada', 'Mantenimiento'))
                );

                CREATE TABLE IF NOT EXISTS tipos_entrada (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo TEXT NOT NULL UNIQUE,
                    nombre TEXT NOT NULL,
                    factor_precio REAL NOT NULL CHECK (factor_precio > 0),
                    estado TEXT NOT NULL CHECK (estado IN ('Activo', 'Inactivo'))
                );

                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo TEXT NOT NULL UNIQUE,
                    nombre TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    precio REAL NOT NULL CHECK (precio >= 0),
                    stock INTEGER NOT NULL CHECK (stock >= 0),
                    estado TEXT NOT NULL CHECK (estado IN ('Activo', 'Inactivo'))
                );

                CREATE TABLE IF NOT EXISTS empleados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo TEXT NOT NULL UNIQUE,
                    nombre_completo TEXT NOT NULL,
                    usuario TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    rol TEXT NOT NULL,
                    estado TEXT NOT NULL CHECK (estado IN ('Activo', 'Inactivo'))
                );

                CREATE TABLE IF NOT EXISTS funciones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pelicula_id INTEGER NOT NULL REFERENCES peliculas(id),
                    sala_id INTEGER NOT NULL REFERENCES salas(id),
                    inicio_iso TEXT NOT NULL,
                    fin_iso TEXT NOT NULL,
                    precio_base REAL NOT NULL CHECK (precio_base >= 0),
                    estado TEXT NOT NULL CHECK (
                        estado IN ('Programada', 'En venta', 'En curso', 'Finalizada', 'Cancelada')
                    ),
                    CHECK (fin_iso > inicio_iso)
                );

                CREATE TABLE IF NOT EXISTS ordenes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    empleado_id INTEGER NOT NULL REFERENCES empleados(id),
                    estado TEXT NOT NULL CHECK (
                        estado IN ('Pendiente', 'Confirmada', 'Pagada', 'Cancelada')
                    ),
                    forma_pago TEXT CHECK (
                        forma_pago IS NULL OR forma_pago IN ('Efectivo', 'Tarjeta', 'Transferencia')
                    ),
                    subtotal REAL NOT NULL DEFAULT 0 CHECK (subtotal >= 0),
                    descuento_pct REAL NOT NULL DEFAULT 0 CHECK (descuento_pct BETWEEN 0 AND 100),
                    descuento_monto REAL NOT NULL DEFAULT 0 CHECK (descuento_monto >= 0),
                    total REAL NOT NULL DEFAULT 0 CHECK (total >= 0),
                    creada_en TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
                );

                CREATE TABLE IF NOT EXISTS orden_entradas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    orden_id INTEGER NOT NULL REFERENCES ordenes(id) ON DELETE CASCADE,
                    funcion_id INTEGER NOT NULL REFERENCES funciones(id),
                    tipo_entrada_id INTEGER NOT NULL REFERENCES tipos_entrada(id),
                    asiento TEXT NOT NULL,
                    precio_unitario REAL NOT NULL CHECK (precio_unitario >= 0)
                );

                CREATE TABLE IF NOT EXISTS asientos_ocupados (
                    funcion_id INTEGER NOT NULL REFERENCES funciones(id),
                    asiento TEXT NOT NULL,
                    orden_id INTEGER NOT NULL REFERENCES ordenes(id) ON DELETE CASCADE,
                    PRIMARY KEY (funcion_id, asiento)
                );

                CREATE TABLE IF NOT EXISTS orden_productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    orden_id INTEGER NOT NULL REFERENCES ordenes(id) ON DELETE CASCADE,
                    producto_id INTEGER NOT NULL REFERENCES productos(id),
                    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
                    precio_unitario REAL NOT NULL CHECK (precio_unitario >= 0),
                    subtotal REAL NOT NULL CHECK (subtotal >= 0)
                );
                """
            )
