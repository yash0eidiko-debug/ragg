import streamlit as st


def apply_styles():

    st.markdown(
        """
<style>

.block-container {
    max-width: 1400px;
    padding-top: 1.5rem;
}

.hero {
    padding: 1.4rem 1.6rem;
    border: 1px solid #26324a;
    border-radius: 18px;
    background:
        linear-gradient(
            135deg,
            #111827,
            #15102b
        );
    margin-bottom: 1rem;
}

.hero h1 {
    margin: 0;
    font-size: 2rem;
}

.hero p {
    color: #94a3b8;
    margin-top: 0.4rem;
}

.source {
    padding: 0.8rem;
    border-left: 3px solid #7c3aed;
    background: #111827;
    border-radius: 8px;
    margin: 0.5rem 0;
}

</style>
""",
        unsafe_allow_html=True,
    )