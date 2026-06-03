import streamlit as st
import re

class SessionMemory:
    def __init__(self):
        if "kraftpack_memory" not in st.session_state:
            st.session_state.kraftpack_memory = {
                "producto": None,
                "cantidad": None,
                "tipo_negocio": None,
                "historial": [],
            }

    def set(self, key, value):
        st.session_state.kraftpack_memory[key] = value

    def get(self, key):
        return st.session_state.kraftpack_memory.get(key)

    def add_message(self, role, content):
        st.session_state.kraftpack_memory["historial"].append(
            {"role": role, "content": content}
        )

    def get_history(self):
        return st.session_state.kraftpack_memory["historial"]

    def extract_context(self, text):
        productos = re.findall(
            r"(papel kraft|bolsa kraft|caja corrugada|envase biodegradable|packaging ecológico)",
            text,
            re.IGNORECASE,
        )
        cantidades = re.findall(r"(\d+)\s*(unidades?|kg|toneladas?|millares?)", text, re.IGNORECASE)
        negocios = re.findall(
            r"(restaurante|tienda|ecommerce|industria|panadería|pastelería|farmacia|supermercado)",
            text,
            re.IGNORECASE,
        )
        if productos:
            self.set("producto", productos[-1].lower())
        if cantidades:
            self.set("cantidad", int(cantidades[-1][0]))
        if negocios:
            self.set("tipo_negocio", negocios[-1].lower())
