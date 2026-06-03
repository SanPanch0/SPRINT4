from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END
from agents.worker_catalogo import handle as catalogo_handle
from agents.worker_cotizador import handle as cotizador_handle
from agents.worker_recomendador import handle as recomendador_handle

class AgentState(TypedDict):
    query: str
    intent: str
    worker_response: str
    final_response: str
    trace: list
    memory: object
    llm: Optional[object]

INTENT_KEYWORDS = {
    "catalogo": ["que productos", "catalogo", "productos disponibles", "que tienen", "listado", "muestrame"],
    "cotizacion": ["cotizar", "cotizacion", "precio", "cuanto cuesta", "costo", "presupuesto", "vale"],
    "recomendacion": ["recomendar", "recomendacion", "que me recomiendas", "sugiere", "sugerencia", "ideal para", "mejor para"],
}

SYSTEM_CLASIFICAR = """Eres un clasificador de intenciones para KraftPack Perú, empresa de empaques.
Clasifica la consulta del usuario en UNA de estas categorías:

- catalogo: el usuario pregunta qué productos hay, características, descripciones, servicios disponibles
- cotizacion: el usuario pide precios, cotizaciones, costos, presupuestos, cuánto vale
- recomendacion: el usuario pide sugerencias, recomendaciones, qué es mejor para su negocio
- general: cualquier otra consulta relacionada a empaques que no encaje claramente

Responde SOLO con la categoría (una palabra)."""

def clasificar_intento_keywords(query):
    query_lower = query.lower().replace("é", "e").replace("á", "a").replace("í", "i").replace("ó", "o").replace("ú", "u")
    for intent, keywords in INTENT_KEYWORDS.items():
        for kw in keywords:
            if kw in query_lower:
                return intent
    if any(p in query_lower for p in ["papel", "kraft", "bolsa", "caja", "envase", "packaging", "empaque"]):
        return "catalogo"
    return "general"

def supervisor_clasificar(state):
    llm = state.get("llm")
    query = state["query"]
    if llm:
        try:
            resp = llm.invoke([
                {"role": "system", "content": SYSTEM_CLASIFICAR},
                {"role": "user", "content": f"Consulta: {query}"},
            ])
            intent = resp.content.strip().lower()
            if intent not in ("catalogo", "cotizacion", "recomendacion", "general"):
                intent = "general"
            state["intent"] = intent
            state["trace"].append({"agente": "Supervisor", "accion": f"LLM clasificó la consulta como: {intent}"})
        except Exception:
            intent = clasificar_intento_keywords(query)
            state["intent"] = intent
            state["trace"].append({"agente": "Supervisor", "accion": f"Fallback keywords — consulta clasificada como: {intent}"})
    else:
        intent = clasificar_intento_keywords(query)
        state["intent"] = intent
        state["trace"].append({"agente": "Supervisor", "accion": f"Keywords — consulta clasificada como: {intent}"})
    return state

def decidir_ruta(state):
    intent = state["intent"]
    if intent == "catalogo":
        return "worker_catalogo"
    elif intent == "cotizacion":
        return "worker_cotizador"
    elif intent == "recomendacion":
        return "worker_recomendador"
    else:
        return "worker_catalogo"

def nodo_catalogo(state):
    try:
        response = catalogo_handle(state["query"], state["memory"], state.get("llm"))
    except Exception as e:
        response = f"Error al consultar catalogo: {str(e)}"
    state["worker_response"] = response
    preview = response[:100] + "..." if len(response) > 100 else response
    state["trace"].append({"agente": "Worker Catalogo", "respuesta": preview})
    return state

def nodo_cotizador(state):
    try:
        response = cotizador_handle(state["query"], state["memory"], state.get("llm"))
    except Exception as e:
        response = f"Error al generar cotizacion: {str(e)}"
    state["worker_response"] = response
    preview = response[:100] + "..." if len(response) > 100 else response
    state["trace"].append({"agente": "Worker Cotizador", "respuesta": preview})
    return state

def nodo_recomendador(state):
    try:
        response = recomendador_handle(state["query"], state["memory"], state.get("llm"))
    except Exception as e:
        response = f"Error al generar recomendacion: {str(e)}"
    state["worker_response"] = response
    preview = response[:100] + "..." if len(response) > 100 else response
    state["trace"].append({"agente": "Worker Recomendador", "respuesta": preview})
    return state

def supervisor_consolidar(state):
    state["final_response"] = state["worker_response"]
    state["trace"].append({"agente": "Supervisor", "accion": "Respuesta consolidada y enviada al usuario"})
    return state

def construir_grafo():
    builder = StateGraph(AgentState)
    builder.add_node("clasificar", supervisor_clasificar)
    builder.add_node("worker_catalogo", nodo_catalogo)
    builder.add_node("worker_cotizador", nodo_cotizador)
    builder.add_node("worker_recomendador", nodo_recomendador)
    builder.add_node("consolidar", supervisor_consolidar)
    builder.set_entry_point("clasificar")
    builder.add_conditional_edges("clasificar", decidir_ruta, {
        "worker_catalogo": "worker_catalogo",
        "worker_cotizador": "worker_cotizador",
        "worker_recomendador": "worker_recomendador",
    })
    builder.add_edge("worker_catalogo", "consolidar")
    builder.add_edge("worker_cotizador", "consolidar")
    builder.add_edge("worker_recomendador", "consolidar")
    builder.add_edge("consolidar", END)
    return builder.compile()

class SupervisorAgent:
    def __init__(self, llm=None):
        self.llm = llm
        self.graph = construir_grafo()

    def process(self, query, memory):
        initial_state = AgentState(
            query=query,
            intent="",
            worker_response="",
            final_response="",
            trace=[],
            memory=memory,
            llm=self.llm,
        )
        try:
            final_state = self.graph.invoke(initial_state)
            return final_state["final_response"], final_state["trace"]
        except Exception as e:
            return f"Error en el sistema multi-agente: {str(e)}", [{"agente": "Sistema", "error": str(e)}]
