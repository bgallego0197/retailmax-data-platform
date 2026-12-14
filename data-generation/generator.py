import math
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from faker import Faker
from pydantic import BaseModel, Field, model_validator


# 1. CONTRATOS DE CONFIGURACIÓN (PYDANTIC)
class MetadataConfig(BaseModel):
    seed: int = Field(default=42, ge=0)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_date_range(self) -> "MetadataConfig":
        if self.end_date <= self.start_date:
            raise ValueError("end_date debe ser mayor que start_date")
        return self


class TableCount(BaseModel):
    count: int = Field(gt=0)


class TablesConfig(BaseModel):
    MSTR_TIENDAS: TableCount
    MSTR_PROVEEDORES: TableCount
    MSTR_ARTICULOS: TableCount
    CRM_MIEMBROS: TableCount
    TRANS_VENTAS: TableCount
    INV_STOCK_DIARIO: TableCount
    POST_DEVOLUCIONES: TableCount


class GeneratorConfig(BaseModel):
    metadata: MetadataConfig
    tables: TablesConfig


def load_config(config_path: Path) -> GeneratorConfig:
    """Lee y valida el archivo YAML de configuración."""
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found at: {config_path}")
    with config_path.open("r", encoding="utf-8") as file:
        raw_config = yaml.safe_load(file)
    return GeneratorConfig(**raw_config)


def generar_MSTR_TIENDAS(config: GeneratorConfig, faker: Faker) -> pd.DataFrame:

    n = config.tables.MSTR_TIENDAS.count

    ciudades_tiendas = {
        "Colombia": ["Bogotá", "Medellín", "Cali", "Barranquilla", "Cartagena"],
        "México": ["Ciudad de México", "Guadalajara", "Monterrey", "Puebla", "Tijuana"],
        "Chile": ["Santiago de Chile", "Valparaíso", "Concepción"],
        "Perú": ["Lima", "Arequipa", "Cusco"],
        "Ecuador": ["Quito", "Guayaquil", "Cuenca"],
    }

    metros2_tiendas = {
        "Hipermercado": (1500, 3000),
        "Supermercado": (800, 1500),
        "Tiendas de conveniencia": (400, 800),
    }

    tiendas = []
    for i in range(n):
        tipo_tienda = np.random.choice(
            ["Hipermercado", "Supermercado", "Tiendas de conveniencia"], p=[0.2, 0.5, 0.3]
        )  # Hay mas probabilidad de que se genere un supermercado
        m2_min, m2_max = metros2_tiendas[tipo_tienda]

        pais = np.random.choice(list(ciudades_tiendas.keys()))
        ciudad = np.random.choice(ciudades_tiendas[pais])

        tiendas.append(
            {
                "id_tienda": i + 1,
                "nom_tienda": faker.word().capitalize(),
                "tipo_tienda": tipo_tienda,
                "id_ciudad": ciudad,
                "id_pais": pais,
                "metros_cuadrados": np.random.randint(m2_min, m2_max),  # Depende del tipo de tienda
                "activo": 1,
                "fec_apertura": faker.date_between(
                    start_date=datetime(1998, 1, 1), end_date=datetime(2023, 12, 31)
                ),  # Inicio de labores en 1998
            }
        )
    df_tiendas = pd.DataFrame(tiendas)
    print(f"Se generaron {len(df_tiendas)} registros para la tabla MSTR_TIENDAS")
    return df_tiendas


def generar_MSTR_PROVEEDORES(config: GeneratorConfig, faker: Faker) -> pd.DataFrame:

    n = config.tables.MSTR_PROVEEDORES.count
    paises = ["Colombia", "México", "Brasil", "China", "EEUU"]  # Principales proveedores en LATAM
    calificaciones = [1, 2, 3, 4, 5]
    proveedores = []
    for i in range(n):
        proveedores.append(
            {
                "id_proveedor": i + 1,
                "razon_social": faker.company(),
                "pais_origen": np.random.choice(paises),
                "tiempo_repo_dias": np.random.randint(1, 30),
                "calificacion_calidad": np.random.choice(
                    calificaciones, p=[0.1, 0.2, 0.4, 0.2, 0.1]
                ),
                "activo": 1,
            }
        )
    df_proveedores = pd.DataFrame(proveedores)
    print(f"Se generaron {len(df_proveedores)} registros para la tabla MSTR_PROVEEDORES")
    return df_proveedores


def generar_MSTR_ARTICULOS(
    config: GeneratorConfig, df_proveedores: pd.DataFrame, faker: Faker
) -> pd.DataFrame:

    n = config.tables.MSTR_ARTICULOS.count
    categorias = {
        "Alimentos y bebidas": {
            "Abarrotes": {"Productos": ["Arroz", "Pasta", "Harinas", "Aceites"], "medida": "kg"},
            "Bebidas": {"Productos": ["Agua", "Gaseosas", "Jugos", "Café"], "medida": "l"},
            "Lácteos": {"Productos": ["Leche", "Queso", "Yogur", "Mantequilla"], "medida": "u"},
            "Snacks": {
                "Productos": ["Papas fritas", "Galletas", "Chocolates", "Frutos secos"],
                "medida": "u",
            },
            "Frutas y verduras": {
                "Productos": ["Frutas", "Verduras", "Tubérculos", "Hierbas"],
                "medida": "kg",
            },
        },
        "Cuidado personal e higiene": {
            "Higiene corporal": {
                "Productos": ["Jabón", "Gel de baño", "Esponjas", "Talco"],
                "medida": "u",
            },
            "Cuidado capilar": {
                "Productos": ["Shampoo", "Acondicionador", "Tratamientos", "Tintes"],
                "medida": "u",
            },
            "Higiene oral": {
                "Productos": ["Crema dental", "Cepillo dental", "Enjuague bucal", "Seda dental"],
                "medida": "u",
            },
            "Cuidado facial": {
                "Productos": ["Limpiadores", "Cremas", "Protector solar", "Mascarillas"],
                "medida": "u",
            },
            "Desodorantes": {"Productos": ["Aerosol", "Roll-on", "Barra", "Gel"], "medida": "u"},
        },
        "Hogar y limpieza": {
            "Lavandería": {
                "Productos": ["Detergente", "Suavizante", "Quitamanchas", "Blanqueador"],
                "medida": "u",
            },
            "Limpieza del hogar": {
                "Productos": ["Limpiapisos", "Desinfectantes", "Cloro", "Multiusos"],
                "medida": "u",
            },
            "Limpieza de cocina": {
                "Productos": ["Lavaplatos", "Esponjas", "Guantes", "Desengrasantes"],
                "medida": "u",
            },
            "Limpieza de baño": {
                "Productos": [
                    "Limpiador sanitario",
                    "Ambientadores",
                    "Removedor de sarro",
                    "Desinfectante",
                ],
                "medida": "u",
            },
            "Desechables": {
                "Productos": ["Bolsas de basura", "Servilletas", "Vasos", "Platos"],
                "medida": "u",
            },
        },
        "Electrónica y tecnología": {
            "Telefonía": {
                "Productos": ["Smartphones", "Teléfonos básicos", "Tablets", "Smartwatch"],
                "medida": "u",
            },
            "Accesorios": {
                "Productos": ["Cargadores", "Fundas", "Cables", "Power Bank"],
                "medida": "u",
            },
            "Computación": {
                "Productos": ["Portátiles", "Computadores", "Monitores", "Impresoras"],
                "medida": "u",
            },
            "Audio": {
                "Productos": ["Audífonos", "Parlantes", "Micrófonos", "Barras de sonido"],
                "medida": "u",
            },
            "Gaming": {
                "Productos": ["Consolas", "Controles", "Videojuegos", "Sillas gamer"],
                "medida": "u",
            },
        },
        "Ropa y calzado básico": {
            "Ropa hombre": {
                "Productos": ["Camisetas", "Camisas", "Jeans", "Ropa interior"],
                "medida": "u",
            },
            "Ropa mujer": {
                "Productos": ["Blusas", "Vestidos", "Leggings", "Ropa interior"],
                "medida": "u",
            },
            "Ropa infantil": {"Productos": ["Niño", "Niña", "Bebé", "Escolar"], "medida": "u"},
            "Calzado": {"Productos": ["Tenis", "Zapatos", "Sandalias", "Botas"], "medida": "u"},
            "Accesorios": {
                "Productos": ["Medias", "Gorras", "Cinturones", "Bufandas"],
                "medida": "u",
            },
        },
        "Bebés y maternidad": {
            "Alimentación": {
                "Productos": ["Fórmulas", "Compotas", "Cereales", "Snacks infantiles"],
                "medida": "u",
            },
            "Pañales": {
                "Productos": ["Desechables", "Ecológicos", "Toallitas húmedas", "Protectores"],
                "medida": "u",
            },
            "Higiene del bebé": {
                "Productos": ["Shampoo", "Jabón", "Crema", "Talco"],
                "medida": "u",
            },
            "Accesorios": {
                "Productos": ["Teteros", "Chupos", "Baberos", "Calienta teteros"],
                "medida": "u",
            },
            "Transporte": {
                "Productos": ["Coches", "Portabebés", "Sillas para carro", "Mochilas"],
                "medida": "u",
            },
        },
    }

    # Calculo de precio promedio por categoría y la desviación estándar para generar precios
    # de productos con lognormal
    precio_categoria = {
        "Alimentos y bebidas": (8.8, 0.6),
        "Cuidado personal e higiene": (9.2, 0.5),
        "Hogar y limpieza": (9.3, 0.6),
        "Electrónica y tecnología": (12.0, 0.9),
        "Ropa y calzado básico": (10.6, 0.8),
        "Bebés y maternidad": (9.8, 0.7),
    }

    productos = []

    for i in range(n):
        cat_n1 = np.random.choice(list(categorias.keys()))
        cat_n2 = np.random.choice(list(categorias[cat_n1].keys()))
        cat_n3 = np.random.choice(categorias[cat_n1][cat_n2]["Productos"])
        medida = categorias[cat_n1][cat_n2]["medida"]
        productos.append(
            {
                "art_id": i + 1,
                "cod_barra": faker.ean13(),
                "desc_art": f"{cat_n1} - {cat_n3}",
                "id_categ_n1": cat_n1,
                "id_categ_n2": cat_n2,
                "id_categ_n3": cat_n3,
                "id_proveedor": np.random.choice(df_proveedores["id_proveedor"].tolist()),
                "precio_lista": round(
                    np.random.lognormal(precio_categoria[cat_n1][0], precio_categoria[cat_n1][1]), 2
                ),
                "peso_kg": round(np.random.uniform(0.1, 50), 2),
                "unid_medida": medida,
                "activo": 1,
                "fec_alta": faker.date_between(
                    start_date=datetime(2020, 1, 1), end_date=datetime(2025, 12, 31)
                ),
            }
        )
    df_articulos = pd.DataFrame(productos)
    print(f"Se generaron {len(df_articulos)} registros para la tabla MSTR_ARTICULOS")
    return df_articulos


def generar_CRM_MIEMBROS(
    config: GeneratorConfig, df_tiendas: pd.DataFrame, faker: Faker
) -> pd.DataFrame:

    n = config.tables.CRM_MIEMBROS.count

    end_date = config.metadata.end_date

    # end_date = pd.Timestamp(config_metadata['end_date'])

    miembros = []

    for i in range(n):
        fec_registro = faker.date_between(start_date=datetime(2019, 1, 1), end_date=end_date)
        # Las compras se realizan después del registro, por eso debe ser mayor o igual
        # a la fecha de registro
        fec_ultima_compra = faker.date_between(start_date=fec_registro, end_date=end_date)

        miembros.append(
            {
                "id_miembro": i + 1,
                "fec_registro": fec_registro,
                "id_ciudad": np.random.choice(df_tiendas["id_ciudad"].tolist()),
                "genero": np.random.choice(
                    ["M", "F", "Hombre", "Mujer", "Otro"], p=[0.3, 0.3, 0.15, 0.15, 0.1]
                ),
                "rango_edad": np.random.choice(
                    ["18-25", "26-35", "36-45", "46-55", "56+"], p=[0.2, 0.25, 0.3, 0.15, 0.1]
                ),
                "canal_pref": np.random.choice(["Online", "Tienda física"], p=[0.4, 0.6]),
                "activo": np.random.choice([0, 1], p=[0.1, 0.9]),
                "fec_ultima_compra": fec_ultima_compra,
            }
        )

    df_miembros = pd.DataFrame(miembros)
    mask_edad = np.random.rand(len(df_miembros)) < 0.05
    mask_genero = np.random.rand(len(df_miembros)) < 0.05
    df_miembros.loc[mask_edad, "rango_edad"] = np.nan
    df_miembros.loc[mask_genero, "genero"] = np.nan
    print(f"Se generaron {len(df_miembros)} registros para la tabla CRM_MIEMBROS")
    return df_miembros


def generar_TRANS_VENTAS(
    config: GeneratorConfig,
    df_tiendas: pd.DataFrame,
    df_articulos: pd.DataFrame,
    df_miembros: pd.DataFrame,
) -> pd.DataFrame:

    n = config.tables.TRANS_VENTAS.count
    end_date = np.datetime64(config.metadata.end_date)
    seed = config.metadata.seed
    muestra_dupli = 50
    n_base = n - muestra_dupli
    # end_date = pd.Timestamp(config_metadata.end_date)

    probabilidades = [
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,  # De 00:00 a las 8:59, esta cerrado
        0.04,
        0.05,
        0.06,  # De 9:00 a 11:59, probabilidad baja de compra
        0.1,
        0.12,
        0.1,  # De 12:00 a 14:59, hora pico de medio día
        0.04,
        0.03,
        0.06,  # De 15:00 a 17:59, probabilidad baja de compra
        0.15,
        0.16,
        0.06,  # De 18:00 a 20:59, hora pico de la tarde
        0.03,
        0,
        0,  # De 21:00 a 23:59, probabilidad baja de compra, cierre de la tienda
    ]

    miembros_ids = df_miembros["id_miembro"].to_numpy()
    miembros_fec_reg = pd.to_datetime(df_miembros["fec_registro"]).to_numpy()
    idx_miembros = np.random.randint(0, len(miembros_ids), size=n_base)
    id_miembro_arr = miembros_ids[idx_miembros]
    fec_reg_arr = miembros_fec_reg[idx_miembros]

    # Fechas de transacción >= fec_registro y <= end_date
    ventana_dias_compra = (end_date - fec_reg_arr).astype("timedelta64[D]").astype(int)
    dias_sumar = (np.random.rand(n_base) * (ventana_dias_compra + 1)).astype(int)
    fec_trans_arr = pd.to_datetime(fec_reg_arr + dias_sumar.astype("timedelta64[D]")).date

    # Horas vectorizadas
    horas = np.random.choice(np.arange(0, 24), size=n_base, p=probabilidades)
    minutos = np.random.randint(0, 60, size=n_base)
    segundos = np.random.randint(0, 60, size=n_base)
    hra_trans_arr = pd.to_datetime(
        pd.Series(horas).astype(str)
        + ":"
        + pd.Series(minutos).astype(str)
        + ":"
        + pd.Series(segundos).astype(str),
        format="%H:%M:%S",
    ).dt.time

    # Artículos con su precio real
    art_ids = df_articulos["art_id"].to_numpy()
    art_precios = df_articulos["precio_lista"].to_numpy()
    idx_art = np.random.randint(0, len(art_ids), size=n_base)

    # Canales y tipos de pago coherentes
    canal_venta_arr = np.random.choice(["Online", "Tienda física"], size=n_base, p=[0.4, 0.6])
    pago_online = np.random.choice(
        ["Tarjeta de débito", "Transferencia bancaria"], size=n_base, p=[0.6, 0.4]
    )
    pago_fisica = np.random.choice(
        ["Efectivo", "Tarjeta de débito", "Transferencia bancaria"], size=n_base, p=[0.5, 0.3, 0.2]
    )
    tipo_pago_arr = np.where(canal_venta_arr == "Online", pago_online, pago_fisica)

    df_ventas_inicial = pd.DataFrame(
        {
            "id_trans": np.arange(1, n_base + 1),
            "id_miembro": id_miembro_arr,
            "id_tienda": np.random.choice(df_tiendas["id_tienda"].to_numpy(), size=n_base),
            "art_id": art_ids[idx_art],
            "fec_trans": fec_trans_arr,
            "hra_trans": hra_trans_arr,
            "qty_vendida": np.random.randint(1, 10, size=n_base),
            "precio_unitario_venta": art_precios[idx_art],
            "descuento_aplicado": np.random.choice(
                [0, 5, 10, 15, 20], size=n_base, p=[0.7, 0.13, 0.09, 0.05, 0.03]
            ),
            "tipo_pago": tipo_pago_arr,
            "canal_venta": canal_venta_arr,
        }
    )

    duplicados = df_ventas_inicial.sample(muestra_dupli, random_state=seed)
    df_ventas = pd.concat([df_ventas_inicial, duplicados], ignore_index=True)
    print(f"Se generaron {len(df_ventas)} registros para la tabla TRANS_VENTAS")
    return df_ventas


def generar_INV_STOCK_DIARIO(
    config: GeneratorConfig, df_tiendas: pd.DataFrame, df_articulos: pd.DataFrame
) -> pd.DataFrame:

    n = config.tables.INV_STOCK_DIARIO.count

    start_date = config.metadata.start_date
    end_date = config.metadata.end_date

    fechas = pd.date_range(start=start_date, end=end_date, freq="2D")
    registros_por_fecha = math.ceil(n / len(fechas))
    fec_snapshot_arr = np.repeat(fechas.to_numpy(), registros_por_fecha)[:n]

    rand = np.random.random(size=n)
    stock_fisico_arr = np.select(
        condlist=[rand < 0.10, rand > 0.95],
        choicelist=[
            np.zeros(n, dtype=int),
            np.random.randint(100, 130, size=n),
        ],
        default=np.random.randint(1, 100, size=n),
    )

    df_stock = pd.DataFrame(
        {
            "id_snapshot": np.arange(1, n + 1),
            "art_id": np.random.choice(df_articulos["art_id"].to_numpy(), size=n),
            "id_tienda": np.random.choice(df_tiendas["id_tienda"].to_numpy(), size=n),
            "fec_snapshot": pd.to_datetime(fec_snapshot_arr).date,
            "stock_fisico": stock_fisico_arr,
            "stock_transito": np.random.randint(0, 20, size=n),
            "stock_reservado": np.random.randint(0, 10, size=n),
            "stock_minimo_config": 1,
            "stock_maximo_config": 100,
        }
    )

    print(f"Se generaron {len(df_stock)} registros para la tabla INV_STOCK_DIARIO")
    return df_stock


def generar_POST_DEVOLUCIONES(config: GeneratorConfig, df_ventas: pd.DataFrame) -> pd.DataFrame:

    n = config.tables.POST_DEVOLUCIONES.count

    transacciones = df_ventas.sample(n, random_state=config.metadata.seed).reset_index(drop=True)

    fechas_trans = pd.to_datetime(transacciones["fec_trans"])
    dias_devolucion = pd.to_timedelta(np.random.randint(1, 30, size=n), unit="D")
    fechas_devolucion = fechas_trans + dias_devolucion

    # Inyección de 10 fechas anómalas (devolución anterior a la compra)
    dias_anomalos = pd.to_timedelta(np.random.randint(1, 5, size=10), unit="D")
    fechas_devolucion.iloc[:10] = fechas_trans.iloc[:10] - dias_anomalos

    valor_venta = transacciones["precio_unitario_venta"] * transacciones["qty_vendida"]
    valor_reem = (valor_venta * (1 - transacciones["descuento_aplicado"] / 100)).round(2)

    motivos = [
        "Artículo dañado o defectuoso",
        "Expectativas no cumplidas",
        "Cliente cambió de idea",
        "Producto equivocado",
        "Otro",
    ]

    df_devoluciones = pd.DataFrame(
        {
            "id_devolucion": np.arange(1, n + 1),
            "id_trans_origen": transacciones["id_trans"],
            "art_id": transacciones["art_id"],
            "id_tienda": transacciones["id_tienda"],
            "fec_devolucion": fechas_devolucion.dt.date,
            "qty_devuelta": transacciones["qty_vendida"],
            "motivo_cod": np.random.choice(motivos, size=n),
            "canal_devolucion": transacciones["canal_venta"],
            "estado_devolucion": np.random.choice(
                ["Procesada", "Rechazada"], size=n, p=[0.95, 0.05]
            ),
            "vr_reembolso": valor_reem,
        }
    )

    print(f"Se generaron {len(df_devoluciones)} registros para la tabla POST_DEVOLUCIONES")
    return df_devoluciones


def exportar_archivos(dataframe_dict: dict[str, pd.DataFrame], output: Path) -> None:

    # Creamos la carpeta si no existe
    output.mkdir(parents=True, exist_ok=True)

    tablas_parquet = ["TRANS_VENTAS", "INV_STOCK_DIARIO"]

    for tabla, df in dataframe_dict.items():
        if tabla in tablas_parquet:
            path_parquet = f"{output}/{tabla}.parquet"
            df.to_parquet(path_parquet, index=False, compression="snappy")
            print(f"Cargada {tabla}.parquet")
        else:
            path_csv = f"{output}/{tabla}.csv"
            df.to_csv(path_csv, index=False)
            print(f"Cargada {tabla}.csv")


if __name__ == "__main__":
    import time

    print("GENERAR DATOS SINTETICOS")
    inicio = time.perf_counter()
    base_dir = Path(__file__).resolve().parent
    config = load_config(base_dir / "config.yaml")

    seed = config.metadata.seed
    np.random.seed(seed)
    faker = Faker("es_CO")
    Faker.seed(seed)

    # Generar
    df_tiendas = generar_MSTR_TIENDAS(config, faker)
    df_proveedores = generar_MSTR_PROVEEDORES(config, faker)
    df_articulos = generar_MSTR_ARTICULOS(config, df_proveedores, faker)
    df_miembros = generar_CRM_MIEMBROS(config, df_tiendas, faker)
    df_ventas = generar_TRANS_VENTAS(config, df_tiendas, df_articulos, df_miembros)
    df_stock = generar_INV_STOCK_DIARIO(config, df_tiendas, df_articulos)
    df_devoluciones = generar_POST_DEVOLUCIONES(config, df_ventas)

    dataframes = {
        "MSTR_TIENDAS": df_tiendas,
        "MSTR_PROVEEDORES": df_proveedores,
        "MSTR_ARTICULOS": df_articulos,
        "CRM_MIEMBROS": df_miembros,
        "TRANS_VENTAS": df_ventas,
        "INV_STOCK_DIARIO": df_stock,
        "POST_DEVOLUCIONES": df_devoluciones,
    }

    print("EXPORTANDO ARCHIVOS")

    exportar_archivos(dataframes, base_dir / "output")
    duracion = time.perf_counter() - inicio
    print(f"Generación completada en {duracion:.2f} segundos (SEED = {seed})")
