from pathlib import Path

import pandas as pd
import pytest
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "data-generation" / "config.yaml"
OUTPUT_DIR = PROJECT_ROOT / "data-generation" / "output"


@pytest.fixture(scope="module")
def config() -> dict:
    """Arrange: Carga el archivo config.yaml con la estructura metadata y tables."""
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="module")
def datasets() -> dict[str, pd.DataFrame]:
    """Arrange: Carga los datasets generados una sola vez en memoria para toda la suite."""
    if not (OUTPUT_DIR / "TRANS_VENTAS.parquet").exists():
        pytest.skip("Datasets locales no generados; omitiendo validación sobre output/.")

    return {
        "MSTR_TIENDAS": pd.read_csv(OUTPUT_DIR / "MSTR_TIENDAS.csv"),
        "MSTR_PROVEEDORES": pd.read_csv(OUTPUT_DIR / "MSTR_PROVEEDORES.csv"),
        "MSTR_ARTICULOS": pd.read_csv(OUTPUT_DIR / "MSTR_ARTICULOS.csv"),
        "CRM_MIEMBROS": pd.read_csv(OUTPUT_DIR / "CRM_MIEMBROS.csv"),
        "TRANS_VENTAS": pd.read_parquet(OUTPUT_DIR / "TRANS_VENTAS.parquet"),
        "INV_STOCK_DIARIO": pd.read_parquet(OUTPUT_DIR / "INV_STOCK_DIARIO.parquet"),
        "POST_DEVOLUCIONES": pd.read_csv(OUTPUT_DIR / "POST_DEVOLUCIONES.csv"),
    }


def test_volumetria_contra_config(config: dict, datasets: dict[str, pd.DataFrame]) -> None:
    """Test 1: Verifica que cada tabla tenga exactamente el count definido en config.yaml."""
    tables_cfg = config["tables"]
    for table_name, table_meta in tables_cfg.items():
        assert len(datasets[table_name]) == table_meta["count"], (
            f"Conteo incorrecto en {table_name}: esperado {table_meta['count']}, "
            f"obtenido {len(datasets[table_name])}"
        )


def test_integridad_referencial_ids(datasets: dict[str, pd.DataFrame]) -> None:
    """Test 2: Verifica que no existan llaves foráneas huérfanas entre hechos y dimensiones."""
    ventas = datasets["TRANS_VENTAS"]
    assert set(ventas["id_tienda"]).issubset(set(datasets["MSTR_TIENDAS"]["id_tienda"]))
    assert set(ventas["art_id"]).issubset(set(datasets["MSTR_ARTICULOS"]["art_id"]))
    assert set(ventas["id_miembro"]).issubset(set(datasets["CRM_MIEMBROS"]["id_miembro"]))

    devoluciones = datasets["POST_DEVOLUCIONES"]
    assert set(devoluciones["id_trans_origen"]).issubset(set(ventas["id_trans"]))


def test_presencia_nulos_crm(datasets: dict[str, pd.DataFrame]) -> None:
    """Test 3: Verifica que CRM_MIEMBROS tenga ~5% de nulos realistas en genero y rango_edad."""
    miembros = datasets["CRM_MIEMBROS"]
    null_ratio_genero = miembros["genero"].isna().mean()
    null_ratio_edad = miembros["rango_edad"].isna().mean()

    assert 0.03 <= null_ratio_genero <= 0.08
    assert 0.03 <= null_ratio_edad <= 0.08


def test_anomalias_y_duplicados_inyectados(datasets: dict[str, pd.DataFrame]) -> None:
    """Test 4: Verifica que la capa raw conserve exactamente los 50 duplicados inyectados."""
    ventas = datasets["TRANS_VENTAS"]

    duplicados = ventas["id_trans"].duplicated().sum()
    assert duplicados == 50

    # Verifica además que los precios unitarios de venta sean mayores a cero
    assert (ventas["precio_unitario_venta"] > 0).all()
