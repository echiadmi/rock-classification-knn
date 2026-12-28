
# ===== LANDING PAGE =====

st.markdown("""
<style>
.hero {
    text-align: center;
    padding: 65px 20px 45px 20px;
    background: linear-gradient(135deg, #111111, #292929);
    border-radius: 18px;
    color: white;
    margin-bottom: 30px;
}

.hero-tag {
    display: inline-block;
    border: 1px solid #aaaaaa;
    border-radius: 30px;
    padding: 7px 18px;
    font-size: 12px;
    letter-spacing: 2px;
    color: #dddddd;
    margin-bottom: 20px;
}

.hero h1 {
    font-size: 43px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 15px;
    color: white;
}

.hero p {
    color: #cccccc;
    font-size: 17px;
    line-height: 1.7;
    max-width: 650px;
    margin: auto;
}

.hero-line {
    width: 65px;
    height: 3px;
    background: white;
    margin: 25px auto;
    border-radius: 5px;
}

.info-text {
    text-align: center;
    color: #777777;
    font-size: 13px;
    margin-top: 12px;
}
</style>

<div class="hero">
    <div class="hero-tag">GMH • ROCK CLASSIFICATION PROJECT</div>
    <h1>DISCOVER THE WORLD OF ROCKS</h1>
    <div class="hero-line"></div>
    <p>
        Every rock has a story. Let AI reveal it.
        Upload a rock image and explore its geological identity
        with our intelligent KNN classification system.
    </p>
</div>

<div style="text-align:center; margin-bottom:10px;">
    <h3 style="font-weight:700;">START YOUR ANALYSIS</h3>
    <p style="color:#888;">
        Upload your rock image below to discover its classification.
    </p>
</div>

""", unsafe_allow_html=True)
