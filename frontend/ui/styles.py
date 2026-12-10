import streamlit as st


def inject_global_styles() -> None:
    """Apply the global Talking Tomatoes theme."""

    st.markdown(
        """
        <style>
        @import url(
            'https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;500;600;700;800;900&display=swap'
        );

        body,
        [data-testid="stApp"] {
            font-family: 'Nunito Sans', sans-serif;
        }

        h1, h2, h3, h4, h5, h6,
        p, label,
        [data-testid="stMarkdownContainer"],
        [data-testid="stCaptionContainer"],
        input, textarea, button {
            font-family: 'Nunito Sans', sans-serif;
        }

        [data-testid="stAppViewContainer"] {
            background-color: #151311;
            color: #F5F1ED;
        }

        [data-testid="stSidebar"] {
            background-color: #1E1A18;
            border-right: 1px solid rgba(255,255,255,0.07);
        }

        [data-testid="stSidebar"] > div:first-child {
            padding-top: 2rem;
        }

        h1, h2, h3, h4 {
            color: #F5F1ED;
        }

        [data-testid="stCaptionContainer"] {
            color: #A9A19B;
        }

        .stButton > button {
            border-radius: 10px;
            border: 1px solid rgba(230,107,82,0.4);
            transition: all 0.2s ease;
        }

        .stButton > button:hover {
            border-color: #E66B52;
            color: #E66B52;
        }

        [data-testid="stChatInput"] {
            border-radius: 14px;
        }

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1500px;
        }

        /* Brand */

        .brand-container {
            display: flex;
            align-items: center;
            gap: 12px;
            padding-bottom: 28px;
        }

        .brand-icon {
            width: 44px;
            height: 44px;
            min-width: 44px;
            border-radius: 14px;
            background: #E66B52;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
        }

        .brand-name {
            font-size: 19px;
            font-weight: 900;
            line-height: 1.1;
            color: #F5F1ED;
        }

        .brand-name span {
            color: #E66B52;
        }

        .menu-label {
            color: #817771;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2px;
            margin: 4px 0 12px 4px;
        }

        /* Sidebar navigation */

        [data-testid="stSidebar"] [data-testid="stRadio"] > div {
            gap: 7px;
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label {
            background: transparent;
            border: 1px solid transparent;
            border-radius: 10px;
            padding: 10px 12px;
            transition: all 0.2s ease;
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
            background: rgba(230,107,82,0.08);
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label:has(
            input:checked
        ) {
            background: rgba(230,107,82,0.13);
            border-color: rgba(230,107,82,0.3);
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label:has(
            input:checked
        ) p {
            color: #E66B52;
            font-weight: 800;
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] input {
            accent-color: #E66B52;
        }

        /* Sidebar profile */

        .sidebar-profile {
            border-top: 1px solid rgba(255,255,255,0.08);
            margin-top: 35px;
            padding: 22px 4px 8px;
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .profile-avatar {
            width: 42px;
            height: 42px;
            min-width: 42px;
            border-radius: 50%;
            background: #70463C;
            color: #F5D7CC;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 900;
            font-size: 14px;
        }

        .profile-name {
            color: #F5F1ED;
            font-size: 13px;
            font-weight: 800;
        }

        .profile-caption {
            color: #928780;
            font-size: 11px;
        }

        /* Top navigation */

        .topbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 5px 0 22px;
            border-bottom: 1px solid rgba(255,255,255,0.07);
            margin-bottom: 28px;
        }

        .breadcrumb {
            color: #918982;
            font-size: 13px;
        }

        .breadcrumb span {
            color: #F5F1ED;
            font-weight: 700;
        }

        .top-avatar {
            width: 36px;
            height: 36px;
            border-radius: 50%;
            background: #70463C;
            color: #F5D7CC;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 12px;
            font-weight: 900;
        }

        /* Welcome banner */

        .welcome-banner {
            position: relative;
            overflow: hidden;
            min-height: 300px;
            padding: 48px 52px;
            border-radius: 20px;
            border: 1px solid rgba(230,107,82,0.2);
            background:
                radial-gradient(
                    circle at 88% 35%,
                    rgba(157,74,49,0.36),
                    transparent 30%
                ),
                radial-gradient(
                    circle at 78% 110%,
                    rgba(111,48,34,0.45),
                    transparent 42%
                ),
                linear-gradient(
                    110deg,
                    #211916 0%,
                    #2B1C18 48%,
                    #382019 100%
                );
            margin-bottom: 32px;
        }

        .welcome-banner::before {
            content: "";
            position: absolute;
            width: 360px;
            height: 360px;
            right: 7%;
            top: -110px;
            border: 1px solid rgba(235,151,116,0.13);
            border-radius: 50%;
            box-shadow:
                0 0 0 35px rgba(235,151,116,0.025),
                0 0 0 75px rgba(235,151,116,0.02);
        }

        .welcome-banner::after {
            content: "";
            position: absolute;
            width: 210px;
            height: 210px;
            right: 13%;
            bottom: -145px;
            border-radius: 50%;
            background: rgba(196,94,60,0.12);
            filter: blur(30px);
        }

        .welcome-content {
            position: relative;
            z-index: 1;
            max-width: 680px;
        }

        .welcome-eyebrow {
            color: #E98268;
            font-size: 11px;
            font-weight: 900;
            letter-spacing: 3px;
            margin-bottom: 18px;
        }

        .welcome-heading {
            color: #F8F3EF !important;
            font-size: clamp(34px, 4vw, 52px);
            font-weight: 900;
            line-height: 1.12;
            letter-spacing: -1.5px;
            margin: 0 0 18px;
        }

        .welcome-heading span {
            color: #E66B52;
        }

        .welcome-description {
            color: #C1B3AB;
            font-size: 15px;
            line-height: 1.7;
            max-width: 510px;
            margin-bottom: 26px;
        }

        .welcome-tagline {
            display: inline-block;
            color: #F0C3B4;
            border: 1px solid rgba(230,107,82,0.42);
            border-radius: 30px;
            padding: 10px 18px;
            font-size: 12px;
            font-weight: 700;
            background: rgba(20,15,13,0.25);
        }

        /* AI companion card */

        .companion-card {
            position: relative;
            overflow: hidden;
            padding: 34px;
            border-radius: 20px;
            border: 1px solid rgba(230,107,82,0.25);
            background:
                radial-gradient(
                    circle at 95% 0%,
                    rgba(160,76,51,0.28),
                    transparent 35%
                ),
                linear-gradient(
                    125deg,
                    #30201C,
                    #251A17 65%,
                    #321E19
                );
            margin-bottom: 16px;
        }

        .companion-icon {
            width: 48px;
            height: 48px;
            border-radius: 14px;
            background: #E66B52;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 23px;
            font-weight: 900;
            margin-bottom: 22px;
        }

        .companion-eyebrow {
            color: #E98268;
            font-size: 10px;
            font-weight: 900;
            letter-spacing: 2.5px;
            margin-bottom: 12px;
        }

        .companion-heading {
            color: #F8F3EF;
            font-size: clamp(27px, 3vw, 38px);
            line-height: 1.2;
            font-weight: 900;
            letter-spacing: -0.8px;
            margin-bottom: 12px;
        }

        .companion-description {
            color: #C1B3AB;
            font-size: 14px;
            line-height: 1.7;
            max-width: 650px;
            margin-bottom: 26px;
        }

        .companion-input-label {
            color: #F0C3B4;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 8px;
        }

        [data-testid="stForm"] {
            background: #191513;
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 13px;
            padding: 16px;
        }

        [data-testid="stForm"] input {
            background: #211C19 !important;
            color: #F5F1ED !important;
            border: 1px solid rgba(255,255,255,0.09) !important;
        }

        [data-testid="stForm"] button {
            background: #E66B52 !important;
            color: white !important;
            border: none !important;
            font-weight: 800 !important;
        }

        [data-testid="stForm"] button:hover {
            background: #D95D45 !important;
            color: white !important;
        }

        /* Section headings */

        .section-heading {
            color: #F5F1ED;
            font-size: 25px;
            font-weight: 900;
            margin-top: 42px;
            margin-bottom: 5px;
        }

        .section-heading span {
            color: #E66B52;
        }

        .section-subtitle {
            color: #A9A19B;
            font-size: 13px;
            margin-bottom: 22px;
        }

        /* Mood discovery cards */

        [class*="st-key-mood_card_"] {
            height: 100%;
        }

        [class*="st-key-mood_card_"] [data-testid="stVerticalBlockBorderWrapper"] {
            height: 100%;
            min-height: 205px;
            background: #1E1A18;
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 15px;
            transition: border-color 0.2s ease;
        }

        [class*="st-key-mood_card_"] [data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: rgba(230,107,82,0.45);
        }

        [class*="st-key-mood_card_"] [data-testid="stVerticalBlock"] {
            min-height: 205px;
            height: 100%;
            display: flex;
            flex-direction: column;
        }

        [class*="st-key-mood_card_"] [data-testid="stMarkdownContainer"] h3 {
            min-height: 36px;
            margin-top: 4px;
            margin-bottom: 12px;
            font-size: 19px;
            font-weight: 800;
        }

        [class*="st-key-mood_card_"] [data-testid="stCaptionContainer"] {
            min-height: 42px;
            line-height: 1.5;
        }

        [class*="st-key-mood_card_"] [data-testid="stButton"] {
            margin-top: auto;
            padding-top: 12px;
        }

        [class*="st-key-mood_card_"] [data-testid="stButton"] button {
            background: rgba(230,107,82,0.08);
            border: 1px solid rgba(230,107,82,0.35);
            color: #F0C3B4;
            font-weight: 800;
        }

        [class*="st-key-mood_card_"] [data-testid="stButton"] button:hover {
            background: #E66B52;
            border-color: #E66B52;
            color: white;
        }

        /* Coming soon */

        .coming-soon {
            background: #1E1A18;
            border: 1px solid rgba(255,255,255,0.07);
            border-radius: 14px;
            padding: 30px;
            color: #A9A19B;
        }

        .coming-soon h3 {
            margin-top: 0;
            color: #F5F1ED;
        }

        /* Library */

        .library-count {
            color: #E98268;
            font-size: 13px;
            font-weight: 800;
            margin-bottom: 18px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )