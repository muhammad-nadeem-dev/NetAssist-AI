APP_CSS = """
<style>

/* ---------- GLOBAL ---------- */

:root {
    --bg-main: #06111f;
    --bg-secondary: #09192b;
    --card: rgba(13, 31, 52, 0.82);
    --card-light: rgba(18, 43, 70, 0.75);
    --border: rgba(60, 190, 255, 0.16);
    --cyan: #20d9ff;
    --blue: #3b82f6;
    --green: #2ee6a6;
    --text: #f4f9ff;
    --muted: #8fa9c1;
}

html,
body,
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(
            circle at 15% 0%,
            rgba(32, 217, 255, 0.10),
            transparent 32%
        ),
        radial-gradient(
            circle at 95% 10%,
            rgba(59, 130, 246, 0.12),
            transparent 32%
        ),
        #06111f;
    color: var(--text);
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1380px;
    padding-top: 1.3rem;
    padding-bottom: 4rem;
}


/* ---------- SIDEBAR ---------- */

[data-testid="stSidebar"] {
    background:
        linear-gradient(
            180deg,
            #08192a 0%,
            #06111f 100%
        );
    border-right: 1px solid rgba(32, 217, 255, 0.12);
}

[data-testid="stSidebar"] h1 {
    color: #ffffff;
    font-weight: 800;
    letter-spacing: -0.5px;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #a7bfd4;
}

[data-testid="stSidebar"] div[role="radiogroup"] label {
    border-radius: 10px;
    padding: 8px 10px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(32, 217, 255, 0.08);
}


/* ---------- HERO ---------- */

.hero {
    position: relative;
    overflow: hidden;
    padding: 1.8rem 2rem;
    margin-bottom: 1.5rem;

    background:
        linear-gradient(
            135deg,
            rgba(13, 36, 61, 0.96),
            rgba(8, 24, 42, 0.94)
        );

    border: 1px solid rgba(32, 217, 255, 0.18);
    border-radius: 20px;

    box-shadow:
        0 20px 50px rgba(0, 0, 0, 0.22),
        inset 0 1px 0 rgba(255, 255, 255, 0.04);
}

.hero::after {
    content: "";
    position: absolute;
    width: 260px;
    height: 260px;
    right: -80px;
    top: -120px;
    border-radius: 50%;
    background: rgba(32, 217, 255, 0.08);
    filter: blur(10px);
}

.hero h1 {
    position: relative;
    z-index: 2;
    margin: 0 0 0.5rem 0;
    color: #ffffff;
    font-size: 2.15rem;
    font-weight: 800;
    letter-spacing: -0.8px;
}

.hero p {
    position: relative;
    z-index: 2;
    margin: 0;
    color: #9db6ca;
    font-size: 1rem;
}


/* ---------- METRICS ---------- */

div[data-testid="stMetric"] {
    min-height: 118px;

    background:
        linear-gradient(
            145deg,
            rgba(15, 38, 63, 0.92),
            rgba(9, 25, 43, 0.92)
        );

    border: 1px solid rgba(32, 217, 255, 0.14);
    border-radius: 16px;
    padding: 18px 18px;

    box-shadow:
        0 10px 30px rgba(0, 0, 0, 0.18);

    transition:
        transform 0.2s ease,
        border-color 0.2s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    border-color: rgba(32, 217, 255, 0.35);
}

div[data-testid="stMetricLabel"] {
    color: #8fa9c1;
}

div[data-testid="stMetricValue"] {
    color: #ffffff;
    font-weight: 800;
}


/* ---------- BUTTONS ---------- */

.stButton > button {
    min-height: 42px;
    border-radius: 10px;
    border: 1px solid rgba(32, 217, 255, 0.22);

    background:
        linear-gradient(
            135deg,
            #087ea4,
            #1557c0
        );

    color: white;
    font-weight: 700;

    box-shadow:
        0 8px 20px rgba(9, 126, 164, 0.18);

    transition:
        all 0.2s ease;
}

.stButton > button:hover {
    border-color: #20d9ff;
    transform: translateY(-1px);

    box-shadow:
        0 10px 28px rgba(32, 217, 255, 0.22);
}


/* ---------- FORMS / INPUTS ---------- */

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: rgba(8, 23, 40, 0.88) !important;
    border: 1px solid rgba(115, 160, 194, 0.20) !important;
    border-radius: 10px !important;
    color: #f4f9ff !important;
}

[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(32, 217, 255, 0.75) !important;

    box-shadow:
        0 0 0 1px rgba(32, 217, 255, 0.18) !important;
}

[data-baseweb="select"] > div {
    background: rgba(8, 23, 40, 0.88);
    border-color: rgba(115, 160, 194, 0.20);
}


/* ---------- EXPANDERS ---------- */

[data-testid="stExpander"] {
    background: rgba(11, 29, 49, 0.72);
    border: 1px solid rgba(32, 217, 255, 0.12);
    border-radius: 12px;
}


/* ---------- DATAFRAMES ---------- */

[data-testid="stDataFrame"] {
    border: 1px solid rgba(32, 217, 255, 0.12);
    border-radius: 14px;
    overflow: hidden;
}


/* ---------- ALERTS ---------- */

[data-testid="stAlert"] {
    border-radius: 12px;
}


/* ---------- DIVIDERS ---------- */

hr {
    border-color: rgba(115, 160, 194, 0.13) !important;
}


/* ---------- CODE ---------- */

code {
    color: #65e6ff !important;
}

[data-testid="stCodeBlock"] {
    border-radius: 12px;
    border: 1px solid rgba(32, 217, 255, 0.12);
}


/* ---------- FILE UPLOADER ---------- */

[data-testid="stFileUploaderDropzone"] {
    background: rgba(9, 25, 43, 0.74);
    border: 1px dashed rgba(32, 217, 255, 0.28);
    border-radius: 14px;
}


/* ---------- PROGRESS ---------- */

[data-testid="stProgress"] > div > div {
    background:
        linear-gradient(
            90deg,
            #20d9ff,
            #3b82f6
        );
}


/* ---------- TEXT ---------- */

h1,
h2,
h3 {
    color: #f7fbff;
}

p,
label {
    color: #d7e5f1;
}

.small-muted {
    color: #829db5;
    font-size: 0.86rem;
}


/* ---------- CUSTOM CARDS ---------- */

.status-card {
    padding: 1.1rem 1.2rem;
    margin-bottom: 0.9rem;

    background:
        linear-gradient(
            145deg,
            rgba(15, 37, 61, 0.88),
            rgba(9, 25, 43, 0.88)
        );

    border: 1px solid rgba(32, 217, 255, 0.13);
    border-radius: 14px;
}


/* ---------- SCROLLBAR ---------- */

::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: #071321;
}

::-webkit-scrollbar-thumb {
    background: #173d5b;
    border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
    background: #206287;
}

</style>
"""
