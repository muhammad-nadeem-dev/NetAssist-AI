import streamlit as st


def hero(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def api_key_warning() -> None:
    st.warning(
        "Groq API key is not configured. "
        "Please open the .env file and add GROQ_API_KEY."
    )


def source_list(results) -> None:
    if not results:
        return

    with st.expander("Knowledge Base Sources"):
        for index, item in enumerate(results, start=1):
            st.markdown(
                f"**Source {index}:** "
                f"`{item.file_name}` — "
                f"Page {item.page_number} "
                f"(Similarity: {item.score:.2f})"
            )


def severity_badge(severity: str) -> None:
    severity = severity or "Unknown"
    st.markdown(f"**Severity:** `{severity}`")


def confidence_bar(confidence: float) -> None:
    try:
        value = float(confidence)
    except (TypeError, ValueError):
        value = 0.0

    value = min(max(value, 0.0), 100.0)

    st.write(f"**Confidence:** {value:.1f}%")
    st.progress(value / 100)
