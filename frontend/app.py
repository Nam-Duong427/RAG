import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="RAG Chat with Documents",
    page_icon="📄",
    layout="wide"
)

st.title("📄 RAG Chat with Documents")

# ── Sidebar: Document Upload ──────────────────────────────────────────────────
with st.sidebar:
    st.header("Upload Documents")
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "txt", "csv"],
        help="Supported formats: PDF, DOCX, TXT, CSV (max 50 MB)"
    )

    if uploaded_file:
        if st.button("Upload & Process", type="primary"):
            with st.spinner("Uploading..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/api/documents",
                        files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)},
                        timeout=30
                    )
                    if response.status_code == 202:
                        data = response.json()
                        st.success(f"✅ Uploaded! Processing in background.\n\nDocument ID: `{data['document_id']}`")
                    else:
                        st.error(f"Upload failed: {response.json().get('detail', 'Unknown error')}")
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to backend. Is it running?")
                except Exception as e:
                    st.error(f"Error: {e}")

    st.divider()

    # Backend health check
    try:
        health = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if health.status_code == 200:
            st.success("🟢 Backend connected")
        else:
            st.warning("🟡 Backend reachable but unhealthy")
    except Exception:
        st.error("🔴 Backend unreachable")

# ── Main: Chat Interface ───────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("citations"):
            with st.expander("📚 Sources"):
                for i, citation in enumerate(msg["citations"], 1):
                    st.markdown(f"**[{i}]** {citation.get('source', 'Unknown')} — *{citation.get('text', '')}*")

# Chat input
if prompt := st.chat_input("Ask a question about your documents..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get response from backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/api/chat",
                    json={
                        "query": prompt,
                        "conversation_history": [
                            {"role": m["role"], "content": m["content"]}
                            for m in st.session_state.messages[:-1]
                        ]
                    },
                    timeout=60
                )

                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "No answer returned.")
                    citations = data.get("citations", [])

                    st.markdown(answer)
                    if citations:
                        with st.expander("📚 Sources"):
                            for i, citation in enumerate(citations, 1):
                                st.markdown(f"**[{i}]** {citation.get('source', 'Unknown')} — *{citation.get('text', '')}*")

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "citations": citations
                    })
                else:
                    error_msg = response.json().get("detail", "Unknown error")
                    st.error(f"Error: {error_msg}")
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"Error: {error_msg}"
                    })

            except requests.exceptions.ConnectionError:
                msg = "Cannot connect to backend. Please ensure the backend service is running."
                st.error(msg)
                st.session_state.messages.append({"role": "assistant", "content": msg})
            except Exception as e:
                msg = f"Unexpected error: {e}"
                st.error(msg)
                st.session_state.messages.append({"role": "assistant", "content": msg})

# Clear chat button
if st.session_state.messages:
    if st.button("🗑️ Clear Chat", key="clear"):
        st.session_state.messages = []
        st.rerun()
