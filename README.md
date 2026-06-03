# KraftPack Peru - Asistente Inteligente Comercial

Sistema multi-agente para la empresa de empaques KraftPack Peru, construido con Streamlit, LangChain, LangGraph y Groq (LLaMA 3 8B).

## Estructura del Proyecto

`
kraftpack/
  app.py                        # Aplicacion principal Streamlit
  agents/
    __init__.py
    supervisor.py               # Agente Supervisor (Sprint 4)
    worker_catalogo.py          # Worker de catalogo
    worker_cotizador.py         # Worker de cotizaciones
    worker_recomendador.py      # Worker de recomendaciones
  tools/
    __init__.py
    catalogo_tool.py            # Herramienta simulada de catalogo
    cotizador_tool.py           # Herramienta simulada de cotizacion
  memory/
    __init__.py
    session_memory.py           # Memoria de sesion (streamlit state)
  .env                          # Variables de entorno (GROQ_API_KEY)
  requirements.txt              # Dependencias
  README.md
`

## Requisitos

- Python 3.11+
- Cuenta en [Groq](https://console.groq.com) para obtener API key

## Instalacion

`ash
pip install -r requirements.txt
`

## Configuracion

Crear archivo .env en la raiz del proyecto:

`
GROQ_API_KEY=tu_api_key_aqui
`

## Ejecucion

`ash
streamlit run app.py
`

## Funcionalidad

### Sprint 3 - Razonamiento y Herramientas
- Agente conversacional que responde consultas sobre empaques
- Herramientas: catalogo, cotizador
- Memoria corta de sesion (recuerda producto, cantidad, tipo de negocio)
- Metodologia CRISP-ML + Scrum

### Sprint 4 - Arquitectura Multi-Agente
- Agente Supervisor que clasifica la consulta y la enruta al worker adecuado
- Worker Catalogo: consulta productos disponibles
- Worker Cotizador: estima precio segun producto y cantidad
- Worker Recomendador: sugiere producto segun tipo de negocio
- Trazabilidad visible de que agente respondio

## Consultas de ejemplo

- "Que productos de papel kraft tienen?"
- "Necesito 500 bolsas con asa, cuanto cuestan?"
- "Soy un restaurante, que me recomiendan?"
- "Caracteristicas de las cajas corrugadas"
