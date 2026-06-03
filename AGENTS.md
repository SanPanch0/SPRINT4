# KraftPack Perú — Agent Guide

## Entrypoint & run
```bash
streamlit run app.py
```
Single Streamlit app, no tests, no linter, no type checker.

## Environment
- `.env` must contain `GROQ_API_KEY=...` (not `placeholder`) — app calls `st.stop()` otherwise.
- Model: `llama3-8b-8192` via `ChatGroq`. Venv at `./venv/`.

## Architecture
- `app.py` — main UI, holds all inline HTML/CSS, two sprint modes via sidebar radio toggle.
- `tools/catalogo_tool.py` — 5 products + 3 services; each product has `id, nombre, categoria, descripcion, precio_unitario, unidad, tipo, disponible, emoji, imagen_url`.
- `tools/cotizador_tool.py` — discounts: 5% ≥100, 10% ≥500, 15% ≥1000 qty. Services → redirect to contact.
- `agents/worker_*.py` — workers return **plain text** strings. Workers use LLM for response generation when available, falling back to plain text formatting.
- `agents/supervisor.py` — LangGraph StateGraph: `clasificar → worker → consolidar`. Intent detection uses **LLM first** (via `ChatGroq`), falling back to keyword matching.
- `memory/session_memory.py` — persists in `st.session_state["kraftpack_memory"]` via `SessionMemory` class.

## App behavior quirks
- **Sprint 3**: tries LLM first; on exception falls back to workers. Accepts all queries unless they match `REJECT_KEYWORDS` (app.py:238 — clima/política/matemáticas/etc).
- **Sprint 4**: tries LLM first (`ChatGroq`) for intent classification; on exception falls back to keyword matching. Unmatched intents → `worker_catalogo`.
- **Product cards**: `app.py` calls `detect_products_from_query()` separately from workers to render 2-column HTML cards via `st.columns(2)` + `st.markdown(unsafe_allow_html=True)`. Product images are `placehold.co` placeholder URLs.
- **Chat styling**: all text forced `#1a1a1a`; assistant messages get `background:#FDF6EC`, `border-left:4px solid #8B5E3C` via CSS targeting `[data-testid="stChatMessageContent"]`.
- **Contact**: `info@kraftpackperu.com` / `+51 936212151` / Cusco, Perú — appended to responses automatically.

## Brand colors (used everywhere in inline HTML)
- Brown: `#8B5E3C`, Olive: `#5C6B2E`
- Light variants: `#F5EDE6`, `#EEF2E6`

## Product data structure
```python
{"id": 1, "nombre": "Bolsa Doypack con Ventana", "categoria": "doypack",
 "descripcion": "...", "precio_unitario": 0.90, "unidad": "unidad",
 "tipo": "producto", "disponible": True, "emoji": "📦",
 "imagen_url": "https://placehold.co/400x240/8B5E3C/white?text=..."}
```
Services omit `precio_unitario`, `unidad`, `imagen_url`; `tipo` is `"servicio"`.

## What NOT to do
- Do NOT add `type: ignore` or typing stubs — not configured.
- Do NOT add tests — none exist, no framework.
- Do NOT add external CSS files — all styles are `st.markdown(f"""<style>...""")` in `app.py`.
- Do NOT use `st.image` for product cards — use `<img>` HTML tags inside `st.markdown`.
