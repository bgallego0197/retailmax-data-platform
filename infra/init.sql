CREATE SCHEMA IF NOT EXISTS raw_data;

    CREATE TABLE IF NOT EXISTS raw_data.MSTR_TIENDAS (
        id_tienda INT,
        nom_tienda VARCHAR(300),
        tipo_tienda VARCHAR(50),
        id_ciudad VARCHAR(100),
        id_pais VARCHAR(50),
        metros_cuadrados INT,
        activo INT,
        fec_apertura DATE
    );
    
    
    CREATE TABLE IF NOT EXISTS raw_data.MSTR_PROVEEDORES (
        id_proveedor INT,
        razon_social VARCHAR(300),
        pais_origen VARCHAR(50),
        tiempo_repo_dias INT,
        calificacion_calidad INT,
        activo INT
    );
    
    
    CREATE TABLE IF NOT EXISTS raw_data.MSTR_ARTICULOS (
        art_id INT,
        cod_barra VARCHAR(20),
        desc_art VARCHAR(300),
        id_categ_n1 VARCHAR(50),
        id_categ_n2 VARCHAR(50),
        id_categ_n3 VARCHAR(50),
        id_proveedor INT,
        precio_lista DECIMAL(10,2),
        peso_kg DECIMAL(8,2),
        unid_medida VARCHAR(20),
        activo INT,
        fec_alta DATE
    );
    
    
    CREATE TABLE IF NOT EXISTS raw_data.CRM_MIEMBROS (
        id_miembro INT,
        fec_registro DATE,
        id_ciudad VARCHAR(100),
        genero VARCHAR(20),
        rango_edad VARCHAR(20),
        canal_pref VARCHAR(50),
        activo INT,
        fec_ultima_compra DATE
    );
    
    CREATE TABLE IF NOT EXISTS raw_data.TRANS_VENTAS (
        id_trans INT,
        id_miembro INT,
        id_tienda INT,
        art_id INT,
        fec_trans DATE,
        hra_trans TIME,
        qty_vendida INT,
        precio_unitario_venta DECIMAL(10,2),
        descuento_aplicado INT,
        tipo_pago VARCHAR(50),
        canal_venta VARCHAR(50)
    );
    
    CREATE TABLE IF NOT EXISTS raw_data.INV_STOCK_DIARIO (
        id_snapshot INT,
        art_id INT,
        id_tienda INT,
        fec_snapshot DATE,
        stock_fisico INT,
        stock_transito INT,
        stock_reservado INT,
        stock_minimo_config INT,
        stock_maximo_config INT
    );
    
    CREATE TABLE IF NOT EXISTS raw_data.POST_DEVOLUCIONES (
        id_devolucion INT,
        id_trans_origen INT,
        art_id INT,
        id_tienda INT,
        fec_devolucion DATE,
        qty_devuelta INT,
        motivo_cod VARCHAR(50),
        canal_devolucion VARCHAR(50),
        estado_devolucion VARCHAR(50),
        vr_reembolso DECIMAL(10,2)
    );