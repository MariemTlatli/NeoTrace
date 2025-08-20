# ui.py
import streamlit as st

def render_sidebar(pages, current_page):
    st.sidebar.title("📄 Pages")
    for i in range(len(pages)):
        col1, col2 = st.sidebar.columns([3, 1])
        col1.button(f"Page {i+1}", key=f"page_{i}", on_click=lambda i=i: st.session_state.update({"current_page": i}))
        if col2.button("❌", key=f"del_{i}"):
            if len(pages) > 1:
                pages.pop(i)
                if st.session_state.current_page >= len(pages):
                    st.session_state.current_page = len(pages) - 1
                st.rerun()

    st.sidebar.button("➕ Nouvelle page", on_click=lambda: pages.append(np.zeros_like(pages[0])) or st.rerun())

    st.sidebar.markdown("### 🖼️ Aperçu PDF")
    if 'pdf_data' in st.session_state and st.session_state.pdf_data:
        st.sidebar.download_button("⬇️ Télécharger PDF", st.session_state.pdf_data, "cahier.pdf", "application/pdf")
    else:
        st.sidebar.info("Appuyez sur 'PDF'")

    return pages