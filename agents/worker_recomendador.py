from tools.catalogo_tool import consultar_catalogo, consultar_servicios

SYSTEM_REC = """Eres un agente de recomendaciones de KraftPack Perú.
Recomiendas productos según el tipo de negocio del cliente, usando los datos reales del catálogo.
Eres consultivo y profesional. Información de contacto: info@kraftpackperu.com, +51 936212151."""

NEGOCIO_MAP = {
    "superfoods": "superfoods",
    "suplementos": "superfoods",
    "nutrición": "superfoods",
    "nutricion": "superfoods",
    "saludable": "superfoods",
    "restaurante": "restaurante",
    "restaurant": "restaurante",
    "comida": "restaurante",
    "delivery": "restaurante",
    "cafetería": "cafeteria",
    "cafeteria": "cafeteria",
    "café": "cafeteria",
    "cafe": "cafeteria",
    "tostador": "cafeteria",
    "tienda": "tienda",
    "boutique": "tienda",
    "retail": "tienda",
    "ecommerce": "ecommerce",
    "e-commerce": "ecommerce",
    "online": "ecommerce",
    "industria": "industria",
    "fábrica": "industria",
    "fabrica": "industria",
    "manufactura": "industria",
    "farmacia": "farmacia",
    "supermercado": "supermercado",
}

RECOMENDACIONES = {
    "superfoods": ["Bolsa Doypack con Ventana", "Bolsa Bilaminada Transparente Mate", "Bolsa Dual Kraft"],
    "restaurante": ["Bolsa Dual Kraft", "Bolsa Doypack con Ventana", "Bolsa Bilaminada Transparente Mate"],
    "cafeteria": ["Bolsa de Café 250g", "Bolsa de Café 500g", "Bolsa Doypack con Ventana"],
    "tienda": ["Bolsa Doypack con Ventana", "Bolsa Dual Kraft", "Bolsa Bilaminada Transparente Mate"],
    "ecommerce": ["Bolsa Doypack con Ventana", "Bolsa Bilaminada Transparente Mate", "Bolsa Dual Kraft"],
    "industria": ["Bolsa Dual Kraft", "Bolsa de Café 500g", "Bolsa Doypack con Ventana"],
    "farmacia": ["Bolsa Bilaminada Transparente Mate", "Bolsa Doypack con Ventana", "Bolsa Dual Kraft"],
    "supermercado": ["Bolsa Dual Kraft", "Bolsa Doypack con Ventana", "Bolsa de Café 250g"],
}

def handle(query, memory, llm):
    memory.extract_context(query)
    tipo_negocio = memory.get("tipo_negocio")
    if tipo_negocio is None:
        query_lower = query.lower()
        for key, value in NEGOCIO_MAP.items():
            if key in query_lower:
                tipo_negocio = value
                memory.set("tipo_negocio", tipo_negocio)
                break
    if tipo_negocio is None:
        return (
            "Para recomendarte el producto ideal, necesito saber tu tipo de negocio. "
            "¿Eres una empresa de superfoods, cafetería, restaurante, tienda, ecommerce, industria, farmacia o supermercado?"
        )
    productos_recomendados = RECOMENDACIONES.get(tipo_negocio, ["Bolsa Doypack con Ventana", "Bolsa Dual Kraft"])
    catalogo = {p["nombre"].lower(): p for p in consultar_catalogo()}

    if llm:
        try:
            productos_str = "\n".join(
                f"- {p['nombre']}: S/ {p['precio_unitario']:.2f} — {p['descripcion']}"
                for nombre_rec in productos_recomendados
                for p in [catalogo.get(nombre_rec.lower())] if p
            )
            resp = llm.invoke([
                {"role": "system", "content": SYSTEM_REC},
                {"role": "user", "content": (
                    f"El usuario tiene un negocio tipo '{tipo_negocio}' y preguntó: '{query}'.\n\n"
                    f"Según el catálogo real, los productos recomendados son:\n{productos_str}\n\n"
                    f"Genera una recomendación consultiva y profesional explicando por qué cada producto es ideal para este tipo de negocio."
                )},
            ])
            return resp.content
        except Exception:
            pass

    respuesta = f"**Recomendaciones para {tipo_negocio.capitalize()}**\n\n"
    respuesta += f"Basado en tu tipo de negocio, estos son los productos que más se ajustan a tus necesidades:\n\n"
    for i, nombre_rec in enumerate(productos_recomendados, 1):
        p = catalogo.get(nombre_rec.lower())
        if p:
            respuesta += f"{i}. **{p['nombre']}** — S/ {p['precio_unitario']:.2f} por {p['unidad']}\n"
            respuesta += f"   {p['descripcion']}\n\n"
    respuesta += "¿Te gustaría una cotización de alguno de estos productos o más información?\n\n"
    respuesta += "---\n*📧 info@kraftpackperu.com | 📞 +51 936212151*"
    return respuesta
