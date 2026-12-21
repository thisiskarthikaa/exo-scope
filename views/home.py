
import streamlit as st

# ============================================================
# EXO-SCOPE | NASA IMAGE COLLECTION
# ============================================================

HERO_IMAGE = (
    "https://science.nasa.gov/wp-content/uploads/2024/05/"
    "gl12b-illustration-less-atmosphere-ac.jpg?format=jpeg&w=4096"
)

ROCKY_PLANET = HERO_IMAGE

TRAPPIST_TRANSIT = (
    "https://assets.science.nasa.gov/content/dam/science/psd/"
    "photojournal/pia/pia22/pia22093/PIA22093.jpg"
)

TRAPPIST_SYSTEM = (
    "https://assets.science.nasa.gov/content/dam/science/psd/"
    "photojournal/pia/pia22/pia22093/PIA22093.jpg"
)

CLOUDY_EXOPLANET = (
    "https://assets.science.nasa.gov/dynamicimage/assets/science/"
    "missions/webb/science/2019/12/"
    "STScI-01EVSV5D36BXWHS7MJXWB1TEQ3.png"
    "?crop=faces%2Cfocalpoint&fit=clip&h=2879&w=3840"
)

TESS_IMAGE = (
    "https://svs.gsfc.nasa.gov/vis/a010000/a012700/a012727/"
    "TESSMDwarfwhaze.jpg"
)

SPACE_IMAGE = (
    "https://d2pn8kiwq2w21t.cloudfront.net/original_images/"
    "jpegPIA26601.jpg"
)


# ============================================================
# GLOBAL STYLING
# ============================================================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500;600&family=Cormorant+Garamond:wght@400;500;600&display=swap');

:root {
    --background: #05060a;
    --white: #f5f1f8;
    --muted: #a49aaa;
    --lavender: #c0a6df;
    --line: rgba(255,255,255,.13);
}

.stApp {
    background: var(--background);
    color: var(--white);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1500px !important;
    padding: 1rem 2rem 3rem !important;
}

#MainMenu, footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* HEADER */

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px 5px 22px;
    border-bottom: 1px solid var(--line);
}

.brand {
    font-family: 'Cormorant Garamond', serif;
    font-size: 27px;
    letter-spacing: 3px;
    color: #f8f3fb;
}

.brand span {
    color: var(--lavender);
}

.top-caption {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 3px;
    color: #958a9e;
}

/* HERO */

.hero {
    min-height: 610px;
    position: relative;
    display: flex;
    align-items: center;
    overflow: hidden;
    padding: 65px 6%;
    margin-top: 20px;
    border: 1px solid rgba(255,255,255,.13);
    border-radius: 3px;

    background-image:
        linear-gradient(
            90deg,
            rgba(3,4,9,.96) 0%,
            rgba(3,4,9,.82) 28%,
            rgba(3,4,9,.28) 55%,
            rgba(3,4,9,.02) 100%
        ),
        linear-gradient(
            0deg,
            rgba(3,4,9,.45),
            transparent 40%
        ),
        var(--hero-image);

    background-size: cover;
    background-position: center center;
    background-repeat: no-repeat;

    animation: heroReveal 1.2s ease both;
}

@keyframes heroReveal {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.hero-content {
    position: relative;
    z-index: 2;
    max-width: 700px;
}

/* HERO EYEBROW */

.eyebrow {
    font-family: 'DM Mono', monospace;
    color: #c6a9df;
    font-size: 10px;
    letter-spacing: 5px;
    line-height: 1.8;
    margin-bottom: 34px;
    display: block;
}

/* HERO TITLE */

.hero-title {
    font-family: 'DM Sans', sans-serif;
    font-size: clamp(76px, 10vw, 135px);
    font-weight: 300;
    letter-spacing: -3px;
    line-height: 1.05;
    color: #fff;
    margin: 0;
    padding: 0;
    white-space: nowrap;
}

.hero-title span {
    color: #c0a6df;
    display: inline-block;
    margin-left: 5px;
}

/* HERO DESCRIPTION */

.hero-copy {
    color: #e0d9e5;
    font-size: 14px;
    line-height: 1.95;
    max-width: 450px;
    margin-top: 32px;
    font-weight: 300;
}

.hero-line {
    width: 85px;
    height: 1px;
    background: linear-gradient(90deg, #d0b3ed, transparent);
    margin: 30px 0 21px;
}

.hero-meta {
    color: #c6b4d3;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 3px;
}

.hero-index {
    position: absolute;
    bottom: 25px;
    right: 28px;
    z-index: 2;
    color: rgba(255,255,255,.65);
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 2px;
}

/* SECTION HEADING */

.section {
    margin: 65px 0 27px;
}

.section-kicker {
    font-family: 'DM Mono', monospace;
    color: #bda1d7;
    font-size: 9px;
    letter-spacing: 4px;
    margin-bottom: 10px;
}

.section-title {
    font-family: 'Cormorant Garamond', serif;
    color: #f5f0f7;
    font-size: 44px;
    font-weight: 500;
    line-height: 1.1;
}

.section-copy {
    color: #9b93a2;
    font-size: 12px;
    margin-top: 9px;
    line-height: 1.8;
}

/* DESTINATION CARDS */

.photo-card {
    height: 315px;
    position: relative;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,.15);
    border-radius: 5px;
    margin-bottom: 13px;
    background-size: cover;
    background-position: center;
    transition: transform .45s ease,
                border-color .45s ease,
                box-shadow .45s ease;
}

.photo-card::before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(
        0deg,
        rgba(3,4,9,.97) 0%,
        rgba(3,4,9,.72) 34%,
        rgba(3,4,9,.08) 100%
    );
    z-index: 1;
    transition: background .4s ease;
}

.photo-card:hover {
    transform: translateY(-6px);
    border-color: rgba(193,164,222,.65);
    box-shadow: 0 18px 45px rgba(0,0,0,.4);
}

.photo-card:hover::before {
    background: linear-gradient(
        0deg,
        rgba(3,4,9,.95) 0%,
        rgba(3,4,9,.50) 42%,
        rgba(3,4,9,.02) 100%
    );
}

.photo-content {
    position: absolute;
    z-index: 3;
    bottom: 22px;
    left: 22px;
    right: 20px;
}

.photo-number {
    color: #c6a8e1;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

.photo-title {
    color: white;
    font-family: 'Cormorant Garamond', serif;
    font-size: 31px;
    font-weight: 600;
    line-height: 1.05;
}

.photo-description {
    color: #d0c9d5;
    font-size: 11px;
    line-height: 1.7;
    max-width: 310px;
    margin-top: 9px;
    font-weight: 300;
}

/* PAGE LINKS */

div[data-testid="stPageLink"] {
    margin: 0 0 25px;
}

div[data-testid="stPageLink"] a {
    background: rgba(174,145,205,.07) !important;
    border: 1px solid rgba(186,157,214,.35) !important;
    border-radius: 2px !important;
    color: #ddcbe9 !important;
    padding: 11px 15px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 9px !important;
    letter-spacing: 1.5px !important;
    transition: .3s ease !important;
}

div[data-testid="stPageLink"] a:hover {
    background: rgba(174,145,205,.18) !important;
    border-color: #c3a5df !important;
    color: white !important;
}

/* CLOSING */

.closing {
    position: relative;
    overflow: hidden;
    margin-top: 35px;
    padding: 55px 45px;
    min-height: 230px;
    border: 1px solid rgba(255,255,255,.15);

    background-image:
        linear-gradient(
            90deg,
            rgba(3,4,9,.96),
            rgba(3,4,9,.60),
            rgba(3,4,9,.22)
        ),
        var(--closing-image);

    background-size: cover;
    background-position: center 48%;
}

.closing-kicker {
    color: #c5a9df;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 3px;
}

.closing-title {
    color: #fff;
    font-family: 'Cormorant Garamond', serif;
    font-size: 42px;
    margin-top: 13px;
    line-height: 1.1;
}

.closing-copy {
    color: #d0c8d5;
    font-size: 12px;
    line-height: 1.9;
    max-width: 580px;
    margin-top: 12px;
    font-weight: 300;
}

/* FOOTER */

.footer {
    display: flex;
    justify-content: space-between;
    border-top: 1px solid var(--line);
    margin-top: 30px;
    padding: 23px 5px 8px;
    color: #88808f;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 2px;
}

.footer span {
    color: #bda5d7;
}

/* RESPONSIVE */

@media(max-width: 750px) {
    [data-testid="stMainBlockContainer"] {
        padding: 1rem 1rem 2rem !important;
    }

    .hero {
        min-height: 480px;
        padding: 40px 7%;
        background-position: 65% center;
    }

    .eyebrow {
        margin-bottom: 27px;
        letter-spacing: 3px;
    }

    .hero-title {
        font-size: clamp(52px, 12vw, 72px);
        letter-spacing: -2px;
        white-space: normal;
    }

    .hero-title span {
        margin-left: 3px;
    }

    .top-caption {
        font-size: 7px;
        letter-spacing: 1px;
    }

    .section-title {
        font-size: 36px;
    }

    .closing {
        padding: 35px 25px;
    }

    .closing-title {
        font-size: 34px;
    }

    .footer {
        flex-direction: column;
        gap: 12px;
    }
}
</style>
""")


# ============================================================
# HEADER
# ============================================================

st.html("""
<div class="topbar">
    <div class="brand">✧ EXO<span>-SCOPE</span></div>
    <div class="top-caption">
        INDEPENDENT EXOPLANET RESEARCH
    </div>
</div>
""")


# ============================================================
# HERO
# ============================================================

st.html(f"""
<section class="hero"
    style="--hero-image: url('{HERO_IMAGE}');">

    <div class="hero-content">

        <div class="eyebrow">
            A JOURNEY INTO DISTANT WORLDS
        </div>

        <h1 class="hero-title">
            EXO-<span>SCOPE</span>
        </h1>

        <div class="hero-copy">
            Beyond the light of distant stars lie worlds waiting
            to be discovered. Explore real telescope observations,
            investigate planetary transits, and uncover the science
            hidden in starlight.
        </div>

        <div class="hero-line"></div>

        <div class="hero-meta">
            OBSERVE &nbsp; / &nbsp; INVESTIGATE &nbsp; / &nbsp; DISCOVER
        </div>

    </div>

    <div class="hero-index">
        EXOPLANET EXPLORATION · 01
    </div>

</section>
""")


# ============================================================
# DESTINATIONS
# ============================================================

st.html("""
<div class="section">
    <div class="section-kicker">01 / THE EXPLORATION</div>
    <div class="section-title">Choose your destination.</div>
    <div class="section-copy">
        From raw observations to the search for worlds beyond our solar system.
    </div>
</div>
""")


missions = [
    {
        "number": "01 / OBSERVE",
        "title": "Observation Explorer",
        "description": "Explore TESS targets, observation sectors, and real astronomical photometry.",
        "page": "views/explorer.py",
        "image": TESS_IMAGE,
        "position": "center 48%",
    },
    {
        "number": "02 / INVESTIGATE",
        "title": "Light-Curve Analysis",
        "description": "Study stellar brightness, compare processing methods, and uncover hidden signals.",
        "page": "views/lightcurve.py",
        "image": CLOUDY_EXOPLANET,
        "position": "center 35%",
    },
    {
        "number": "03 / DETECT",
        "title": "Transit Detection",
        "description": "Search for periodic dips in starlight that may reveal an orbiting planet.",
        "page": "views/detection.py",
        "image": TRAPPIST_TRANSIT,
        "position": "center 45%",
    },
    {
        "number": "04 / DISCOVER",
        "title": "Scientific Results",
        "description": "Examine fitted parameters, statistical evidence, and candidate validation.",
        "page": "views/results.py",
        "image": TRAPPIST_SYSTEM,
        "position": "center 45%",
    },
    {
        "number": "05 / UNDERSTAND",
        "title": "Methodology",
        "description": "Explore the algorithms, scientific decisions, and limitations behind the pipeline.",
        "page": "views/methodology.py",
        "image": ROCKY_PLANET,
        "position": "center center",
    },
    {
        "number": "06 / EXPLORE",
        "title": "About & References",
        "description": "Discover the research background, project architecture, and scientific sources.",
        "page": "views/about.py",
        "image": SPACE_IMAGE,
        "position": "center 45%",
    },
]


# ============================================================
# CARD RENDERING
# ============================================================

for i in range(0, len(missions), 3):

    columns = st.columns(3, gap="medium")

    for col, mission in zip(columns, missions[i:i + 3]):

        with col:

            st.html(f"""
            <div class="photo-card"
                style="
                    background-image: url('{mission["image"]}');
                    background-position: {mission["position"]};
                ">

                <div class="photo-content">

                    <div class="photo-number">
                        {mission["number"]}
                    </div>

                    <div class="photo-title">
                        {mission["title"]}
                    </div>

                    <div class="photo-description">
                        {mission["description"]}
                    </div>

                </div>
            </div>
            """)

            st.page_link(
                mission["page"],
                label="EXPLORE DESTINATION ↗",
                use_container_width=True
            )


# ============================================================
# CLOSING SECTION
# ============================================================

st.html(f"""
<div class="closing"
    style="--closing-image: url('{TRAPPIST_SYSTEM}');">

    <div class="closing-kicker">
        SOMEWHERE, AROUND ANOTHER STAR...
    </div>

    <div class="closing-title">
        There are worlds we haven't seen yet.
    </div>

    <div class="closing-copy">
        EXO-SCOPE brings together astronomical observations,
        data analysis, and statistical investigation to explore
        the possibility of planets beyond our solar system.
    </div>

</div>

<div class="footer">
    <div>EXO-SCOPE <span>· 2026</span></div>
    <div>BUILT WITH CURIOSITY ✦ DRIVEN BY SCIENCE</div>
</div>
""")
