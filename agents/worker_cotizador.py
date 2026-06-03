from tools.cotizador_tool import calcular_cotizacion
from tools.catalogo_tool import buscar_producto
import re

SYSTEM_COT = """Eres un agente de cotizaciones de KraftPack Perú.
Generas cotizaciones detalladas y profesionales con los precios reales del sistema.
Aplicas descuentos por volumen: 5% (100+), 10% (500+), 15% (1000+).
Información de contacto: info@kraftpackperu.com, +51 936212151."""

def handle(query, memory, llm):
    memory.extract_context(query)
    cantidad = memory.get("cantidad")
    if cantidad is None:
        match = re.search(r"(\d+)", query)
        if match:
            cantidad = int(match.group(1))
        else:
            return "Por favor, indica una cantidad para la cotización (ej: '100 bolsas doypack')."
    memory.set("cantidad", cantidad)
    producto_mem = memory.get("producto")
    resultados = None
    if producto_mem:
        resultados = buscar_producto(producto_mem)
    if not resultados:
        resultados = buscar_producto(query)
    if not resultados:
        return (
            "No pude identificar el producto. Por favor menciona un producto específico:\n"
            "- **Bolsa Doypack con Ventana**\n"
            "- **Bolsa Dual Kraft**\n"
            "- **Bolsa Bilaminada Transparente Mate**\n"
            "- **Bolsa de Café 250g / 500g**"
        )
    producto = resultados[0]
    cotizacion = calcular_cotizacion(producto["id"], cantidad)
    if "error" in cotizacion:
        return cotizacion["error"]
    memory.set("producto", producto["nombre"])

    if cotizacion.get("tipo") == "servicio":
        return (
            f"**{cotizacion['producto']}**\n\n"
            f"{cotizacion['mensaje']}\n\n"
            f"📧 {cotizacion['email']} | 📞 {cotizacion['telefono']}"
        )

    if llm:
        try:
            resp = llm.invoke([
                {"role": "system", "content": SYSTEM_COT},
                {"role": "user", "content": (
                    f"Genera una cotización profesional para:\n"
                    f"Producto: {cotizacion['producto']}\n"
                    f"Cantidad: {cotizacion['cantidad']:,} unidades\n"
                    f"Precio unitario: S/ {cotizacion['precio_unitario']:.2f}\n"
                    f"Subtotal: S/ {cotizacion['subtotal']:.2f}\n"
                    f"Descuento: {cotizacion['descuento_porcentaje']}% (S/ {cotizacion['descuento_monto']:.2f})\n"
                    f"Total: S/ {cotizacion['total']:.2f}"
                )},
            ])
            return resp.content
        except Exception:
            pass

    respuesta = "**Cotización - KraftPack Perú**\n\n"
    respuesta += f"**Producto:** {cotizacion['producto']}\n"
    respuesta += f"**Cantidad:** {cotizacion['cantidad']:,} unidades\n"
    respuesta += f"**Precio unitario:** S/ {cotizacion['precio_unitario']:.2f}\n"
    respuesta += f"**Subtotal:** S/ {cotizacion['subtotal']:.2f}\n"
    if cotizacion['descuento_porcentaje'] > 0:
        respuesta += f"**Descuento ({cotizacion['descuento_porcentaje']}%):** -S/ {cotizacion['descuento_monto']:.2f}\n"
    respuesta += f"**Total:** S/ {cotizacion['total']:.2f}\n"
    respuesta += "\n---\n*📧 info@kraftpackperu.com | 📞 +51 936212151*"
    return respuesta
