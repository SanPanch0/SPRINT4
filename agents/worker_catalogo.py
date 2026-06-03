from tools.catalogo_tool import consultar_catalogo, consultar_servicios, buscar_producto

SYSTEM_CAT = """Eres un agente de catálogo de KraftPack Perú, empresa peruana de empaques.
Tu función es presentar los productos y servicios disponibles de manera clara y profesional.
Basas tu respuesta en los datos REALES del catálogo. NO inventes productos.
Información de contacto: info@kraftpackperu.com, +51 936212151, Cusco, Perú."""

def handle(query, memory, llm):
    memory.extract_context(query)
    texto_busqueda = query.lower()

    if any(p in texto_busqueda for p in ["doypack", "ventana", "zip", "cierre", "superfoods", "suplementos"]):
        resultados = buscar_producto("doypack")
    elif "dual" in texto_busqueda:
        resultados = buscar_producto("dual kraft")
    elif any(p in texto_busqueda for p in ["bilaminada", "transparente mate", "granel", "semillas", "frutos secos"]):
        resultados = buscar_producto("bilaminada")
    elif any(p in texto_busqueda for p in ["café", "cafe", "250g", "500g", "trilaminado"]):
        resultados = buscar_producto("café")
    elif any(p in texto_busqueda for p in ["asesoría", "asesoria", "consultoría", "consultoria"]):
        resultados = consultar_servicios()
        resultados = [s for s in resultados if "asesor" in s["nombre"].lower()]
    elif any(p in texto_busqueda for p in ["personalización", "personalizacion", "impresión", "impresion", "serigrafiado", "logo", "diseño"]):
        resultados = consultar_servicios()
        resultados = [s for s in resultados if "personalización" in s["nombre"].lower() or "impresión" in s["nombre"].lower()]
    elif any(p in texto_busqueda for p in ["envío", "envio", "mayor", "menor", "cusco"]):
        resultados = consultar_servicios()
        resultados = [s for s in resultados if "mayor" in s["nombre"].lower()]
    elif any(p in texto_busqueda for p in ["servicio", "contacto", "información", "informacion"]):
        resultados = consultar_servicios()
    else:
        resultados = consultar_catalogo()

    if not resultados:
        return (
            "No encontré productos que coincidan con tu consulta. "
            "Puedes preguntar por:\n"
            "- **Bolsas Doypack** con ventana\n"
            "- **Bolsas Dual Kraft**\n"
            "- **Bolsas Bilaminadas Transparente Mate**\n"
            "- **Bolsas de Café** 250g o 500g\n"
            "- **Servicios:** asesoría, personalización, envíos\n"
            "- **Contacto:** info@kraftpackperu.com | +51 936212151"
        )

    if llm:
        try:
            productos_str = "\n".join(
                f"- {p['nombre']}: {p['descripcion']} {'Precio: S/ ' + str(p['precio_unitario']) + ' por ' + p['unidad'] if p.get('precio_unitario') else 'Servicio'}"
                for p in resultados
            )
            resp = llm.invoke([
                {"role": "system", "content": SYSTEM_CAT},
                {"role": "user", "content": f"El usuario preguntó: '{query}'\n\nEstos son los productos/servicios reales disponibles:\n{productos_str}\n\nPresenta esta información de forma natural y comercial."},
            ])
            respuesta = resp.content
            return respuesta
        except Exception:
            pass

    respuesta = "**Productos disponibles en KraftPack Perú:**\n\n"
    for p in resultados:
        disp = "✅ Disponible" if p["disponible"] else "❌ No disponible"
        if p.get("tipo") == "servicio":
            respuesta += f"**🔧 {p['nombre']}**\n"
            respuesta += f"   {p['descripcion']}\n"
        else:
            respuesta += f"**📦 {p['nombre']}**\n"
            respuesta += f"   {p['descripcion']}\n"
            respuesta += f"   Precio: S/ {p['precio_unitario']:.2f} por {p['unidad']} | {disp}\n"
        respuesta += "\n"

    respuesta += "---\n*📧 info@kraftpackperu.com | 📞 +51 936212151*"
    return respuesta
