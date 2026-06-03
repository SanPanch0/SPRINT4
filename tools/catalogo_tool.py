PRODUCTOS = [
    {
        "id": 1,
        "nombre": "Bolsa Doypack con Ventana",
        "categoria": "doypack",
        "descripcion": "Bolsa con cierre zip y ventana transparente. Alta resistencia para alimentos secos, superfoods, suplementos y snacks.",
        "precio_unitario": 0.90,
        "unidad": "unidad",
        "tipo": "producto",
        "disponible": True,
        "emoji": "\U0001f4e6",
        "imagen_url": "https://placehold.co/400x240/8B5E3C/white?text=Doypack+con+Ventana&font=raleway",
    },
    {
        "id": 2,
        "nombre": "Bolsa Dual Kraft",
        "categoria": "dual_kraft",
        "descripcion": "Bolsa con frente transparente y dorso kraft. Combina visibilidad del producto con estética natural. Ideal para alimentos y snacks.",
        "precio_unitario": 0.75,
        "unidad": "unidad",
        "tipo": "producto",
        "disponible": True,
        "emoji": "\U0001f9f1",
        "imagen_url": "https://placehold.co/400x240/5C6B2E/white?text=Dual+Kraft&font=raleway",
    },
    {
        "id": 3,
        "nombre": "Bolsa Bilaminada Transparente Mate",
        "categoria": "bilaminada",
        "descripcion": "Bolsa bilaminada con acabado mate. Perfecta para semillas, frutos secos, cereales y productos a granel.",
        "precio_unitario": 0.65,
        "unidad": "unidad",
        "tipo": "producto",
        "disponible": True,
        "emoji": "\U0001f3f3",
        "imagen_url": "https://placehold.co/400x240/2E6B5C/white?text=Bilaminada+Mate&font=raleway",
    },
    {
        "id": 4,
        "nombre": "Bolsa de Caf\u00e9 250g",
        "categoria": "cafe",
        "descripcion": "Bolsa trilaminado de 8 sellos con alta barrera. Conserva aroma y frescura. V\u00e1lvula desgasificadora opcional. Capacidad 250g.",
        "precio_unitario": 1.20,
        "unidad": "unidad",
        "tipo": "producto",
        "disponible": True,
        "emoji": "\u2615",
        "imagen_url": "https://placehold.co/400x240/8B5E3C/white?text=Cafe+250g&font=raleway",
    },
    {
        "id": 5,
        "nombre": "Bolsa de Caf\u00e9 500g",
        "categoria": "cafe",
        "descripcion": "Bolsa trilaminado de 8 sellos con alta barrera. Conserva aroma y frescura. V\u00e1lvula desgasificadora opcional. Capacidad 500g.",
        "precio_unitario": 1.80,
        "unidad": "unidad",
        "tipo": "producto",
        "disponible": True,
        "emoji": "\u2615",
        "imagen_url": "https://placehold.co/400x240/5C3E2E/white?text=Cafe+500g&font=raleway",
    },
]

SERVICIOS = [
    {
        "id": 6,
        "nombre": "Asesor\u00eda en Empaques",
        "categoria": "servicios",
        "descripcion": "Te guiamos en la elecci\u00f3n del material, tama\u00f1o y presentaci\u00f3n ideal para tu producto.",
        "tipo": "servicio",
        "disponible": True,
        "emoji": "\U0001f527",
    },
    {
        "id": 7,
        "nombre": "Personalizaci\u00f3n e Impresi\u00f3n",
        "categoria": "servicios",
        "descripcion": "Impresi\u00f3n personalizada con serigrafiado, logotipos y dise\u00f1o a medida para tu marca.",
        "tipo": "servicio",
        "disponible": True,
        "emoji": "\U0001f3a8",
    },
    {
        "id": 8,
        "nombre": "Venta por Mayor y Menor",
        "categoria": "servicios",
        "descripcion": "Ventas al por mayor y menor con env\u00edo a todo el Per\u00fa desde Cusco. Consulta por vol\u00famenes.",
        "tipo": "servicio",
        "disponible": True,
        "emoji": "\U0001f69a",
    },
]

INFORMACION_CONTACTO = {
    "email": "info@kraftpackperu.com",
    "telefono": "+51 936212151",
    "ubicacion": "Cusco, Perú",
}

def consultar_catalogo(categoria=None, tipo=None):
    items = PRODUCTOS.copy()
    if categoria:
        items = [p for p in items if p["categoria"] == categoria]
    if tipo:
        items = [p for p in items if p["tipo"] == tipo]
    return items

def consultar_servicios():
    return list(SERVICIOS)

def buscar_producto(texto):
    texto = texto.lower()
    resultados = [p for p in PRODUCTOS if texto in p["nombre"].lower() or texto in p["categoria"].lower() or texto in p["descripcion"].lower()]
    if not resultados:
        resultados = [s for s in SERVICIOS if texto in s["nombre"].lower() or texto in s["categoria"].lower() or texto in s["descripcion"].lower()]
    return resultados

def obtener_producto(producto_id):
    for p in PRODUCTOS + SERVICIOS:
        if p["id"] == producto_id:
            return p
    return None
