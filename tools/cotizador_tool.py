from tools.catalogo_tool import obtener_producto

def calcular_cotizacion(producto_id, cantidad):
    producto = obtener_producto(producto_id)
    if producto is None:
        return {"error": "Producto no encontrado"}
    if not producto["disponible"]:
        return {"error": f"El producto '{producto['nombre']}' no está disponible actualmente"}
    if producto.get("tipo") == "servicio":
        return {
            "tipo": "servicio",
            "producto": producto["nombre"],
            "mensaje": f"Para {' '.join(producto['nombre'].lower().split())}, contáctanos a info@kraftpackperu.com o llámanos al +51 936212151 para un presupuesto personalizado.",
            "email": "info@kraftpackperu.com",
            "telefono": "+51 936212151",
        }
    precio_unitario = producto["precio_unitario"]
    subtotal = precio_unitario * cantidad
    if cantidad >= 1000:
        descuento_porcentaje = 15
    elif cantidad >= 500:
        descuento_porcentaje = 10
    elif cantidad >= 100:
        descuento_porcentaje = 5
    else:
        descuento_porcentaje = 0
    descuento_monto = round(subtotal * descuento_porcentaje / 100, 2)
    total = round(subtotal - descuento_monto, 2)
    return {
        "tipo": "producto",
        "producto": producto["nombre"],
        "producto_id": producto_id,
        "cantidad": cantidad,
        "precio_unitario": precio_unitario,
        "subtotal": round(subtotal, 2),
        "descuento_porcentaje": descuento_porcentaje,
        "descuento_monto": descuento_monto,
        "total": total,
        "moneda": "PEN",
    }
