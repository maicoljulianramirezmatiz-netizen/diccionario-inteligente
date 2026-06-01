import streamlit as st
import requests

st.set_page_config(page_title="Diccionario Inteligente", page_icon="📖")
st.title("📖 Diccionario Inteligente")
st.caption("Busca una palabra en inglés y obtén su definición, sinónimos, pronunciación y ejemplos.")

palabra = st.text_input("Escribe una palabra en inglés", placeholder="Ej: hello, universe, dream...")

if palabra:
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{palabra.strip().lower()}"
    try:
        with st.spinner("Buscando..."):
            respuesta = requests.get(url, timeout=10)
        if respuesta.status_code == 200:
            data = respuesta.json()[0]
            st.header(data["word"])

            for p in data.get("phonetics", []):
                if p.get("text"):
                    st.markdown(f"🔤 **Pronunciación:** `{p['text']}`")
                    break

            for p in data.get("phonetics", []):
                if p.get("audio") and p["audio"].strip():
                    audio_url = p["audio"]
                    if audio_url.startswith("//"):
                        audio_url = "https:" + audio_url
                    try:
                        audio_resp = requests.get(audio_url, timeout=10)
                        if audio_resp.status_code == 200:
                            st.audio(audio_resp.content, format="audio/mpeg")
                    except Exception:
                        st.warning("⚠️ No se pudo cargar el audio.")
                    break

            st.divider()

            for m in data.get("meanings", []):
                st.subheader(f"📌 {m.get('partOfSpeech', '').capitalize()}")
                sinM = m.get("synonyms", [])
                antM = m.get("antonyms", [])
                for i, d in enumerate(m.get("definitions", []), 1):
                    definicion = d.get("definition", "")
                    with st.expander(f"Definición {i}: {definicion[:80]}..."):
                        st.write("📝 **Definición:**", definicion)
                        if d.get("example"):
                            st.write("💬 **Ejemplo:**", f"*{d['example']}*")
                        sins = d.get("synonyms", []) or sinM
                        ants = d.get("antonyms", []) or antM
                        if sins:
                            st.write("✅ **Sinónimos:**", ", ".join(sins[:8]))
                        if ants:
                            st.write("❌ **Antónimos:**", ", ".join(ants[:8]))

        elif respuesta.status_code == 404:
            st.error("❌ Palabra no encontrada. Verifica la ortografía.")
        elif respuesta.status_code == 429:
            st.warning("⚠️ Demasiadas peticiones. Espera un momento.")
        else:
            st.error(f"❌ Error: código {respuesta.status_code}")

    except requests.exceptions.Timeout:
        st.error("⏱️ La API tardó demasiado. Intenta de nuevo.")
    except requests.exceptions.ConnectionError:
        st.error("🌐 Sin conexión a internet.")
    except Exception as e:
        st.error(f"❌ Error inesperado: {e}")