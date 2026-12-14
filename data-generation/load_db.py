import io
import os
import time
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv


def get_db_connection() -> psycopg.Connection:

    # Conexión a la BD usando variables de entorno
    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")

    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )


def carga_df_DB(
    conn: psycopg.Connection,
    df: pd.DataFrame,
    schema: str,
    table_name: str,
) -> None:
    # Usar el buffer para cargar el DataFrame en la tabla de PostgreSQL
    full_table = f"{schema}.{table_name}"
    columns = ", ".join(df.columns)

    buffer = io.StringIO()
    df.to_csv(buffer, index=False, header=False, na_rep="\\N")
    buffer.seek(0)

    copy_sql = f"COPY {full_table} ({columns}) FROM STDIN WITH (FORMAT csv, NULL '\\N')"

    with conn.cursor() as cur:
        cur.execute(f"TRUNCATE TABLE {full_table};")
        with cur.copy(copy_sql) as copy:
            copy.write(buffer.getvalue())

    conn.commit()
    print(f"Cargados {len(df):,} registros en {full_table}")


def main() -> None:
    inicio = time.perf_counter()
    output_dir = Path(__file__).resolve().parent / "output"
    schema = "raw_data"

    # Orden: primero dimensiones maestras, luego hechos transaccionales
    files_to_load = [
        ("mstr_tiendas", output_dir / "MSTR_TIENDAS.csv"),
        ("mstr_proveedores", output_dir / "MSTR_PROVEEDORES.csv"),
        ("mstr_articulos", output_dir / "MSTR_ARTICULOS.csv"),
        ("crm_miembros", output_dir / "CRM_MIEMBROS.csv"),
        ("trans_ventas", output_dir / "TRANS_VENTAS.parquet"),
        ("inv_stock_diario", output_dir / "INV_STOCK_DIARIO.parquet"),
        ("post_devoluciones", output_dir / "POST_DEVOLUCIONES.csv"),
    ]

    print("INICIANDO INGESTA MASIVA A POSTGRESQL (CAPA RAW)")
    with get_db_connection() as conn:
        for table_name, file_path in files_to_load:
            if not file_path.exists():
                raise FileNotFoundError(f"Archivo no encontrado: {file_path}")

            df = (
                pd.read_parquet(file_path)
                if file_path.suffix == ".parquet"
                else pd.read_csv(file_path)
            )
            carga_df_DB(conn, df, schema, table_name)

    duracion = time.perf_counter() - inicio
    print(f"Ingesta completa finalizada en {duracion:.2f} segundos.")


if __name__ == "__main__":
    main()
