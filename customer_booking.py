import streamlit as st
import requests
from datetime import date, time

API_URL = "https://disney-kids-salon-api.onrender.com"

st.set_page_config(
    page_title="Disney Kids Salon - Online Booking",
    page_icon="✂️",
    layout="centered"
)

# ==============================
# PREMIUM BLACK & GOLD THEME
# ==============================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: #101010;
    color: #F5F0E6;
}

/* Main content */
.block-container {
    max-width: 850px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

/* Smooth page animation */
.block-container {
    animation: pageEnter 0.8s ease;
}

@keyframes pageEnter {
    from {
        opacity: 0;
        transform: translateY(15px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Main title */
h1 {
    color: #D8BD80 !important;
    font-family: Georgia, serif !important;
    font-size: 42px !important;
    font-weight: bold !important;
    text-align: center;
}

/* Headings */
h2, h3 {
    color: #D8BD80 !important;
    font-family: Georgia, serif !important;
}

/* Normal text */
p, label, span {
    color: #E8E2D6;
}

/* Intro text */
.welcome-text {
    text-align: center;
    color: #BDB5A8;
    font-size: 16px;
    margin-bottom: 25px;
}

/* Booking card */
[data-testid="stForm"] {
    background: linear-gradient(
        145deg,
        #1D1B19,
        #141414
    );
    padding: 30px;
    border: 1px solid #57472F;
    border-radius: 18px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.4);
    transition: 0.3s ease;
}

[data-testid="stForm"]:hover {
    border-color: #B99A60;
    box-shadow: 0 10px 35px rgba(190,155,90,0.12);
}

/* Input fields */
.stTextInput input,
.stDateInput input,
.stTimeInput input {
    background-color: #252321 !important;
    color: #F5F0E6 !important;
    border: 1px solid #554832 !important;
    border-radius: 9px !important;
}

/* Select boxes */
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #252321 !important;
    color: #F5F0E6 !important;
    border-color: #554832 !important;
    border-radius: 9px !important;
}

/* Input focus */
.stTextInput input:focus,
.stDateInput input:focus,
.stTimeInput input:focus {
    border-color: #D8BD80 !important;
    box-shadow: 0 0 8px rgba(216,189,128,0.3) !important;
}

/* Form labels */
.stTextInput label,
.stDateInput label,
.stTimeInput label,
.stSelectbox label {
    color: #D8BD80 !important;
    font-weight: 600 !important;
}

/* Booking button */
.stFormSubmitButton button {
    background: linear-gradient(
        135deg,
        #D5AD83,
        #B98269
    ) !important;
    color: #211A15 !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: bold !important;
    padding: 12px 20px !important;
    width: 100%;
    transition: all 0.3s ease;
}

/* Button hover */
.stFormSubmitButton button:hover {
    transform: translateY(-3px);
    box-shadow: 0 7px 20px rgba(213,173,131,0.3);
}

/* Success and error messages */
[data-testid="stAlert"] {
    border-radius: 12px;
    border: 1px solid #8B744A;
}

/* Divider */
hr {
    border-color: #57472F;
}

/* Footer */
.footer {
    text-align: center;
    color: #9D9486;
    font-size: 13px;
    margin-top: 35px;
}

/* Mobile adjustments */
@media (max-width: 600px) {
    h1 {
        font-size: 30px !important;
    }

    [data-testid="stForm"] {
        padding: 18px;
    }
}

/* Accessibility */
@media (prefers-reduced-motion: reduce) {
    .block-container,
    [data-testid="stForm"],
    .stFormSubmitButton button {
        animation: none !important;
        transition: none !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==============================
# PAGE HEADER
# ==============================

st.markdown(
    "<h1>✂️ Disney Kids Salon</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<h3 style='text-align:center;'>Book Your Child's Appointment</h3>",
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="welcome-text">
        Welcome! Give your child a wonderful salon experience.
        <br>
        Please complete the booking form below.
    </div>
    """,
    unsafe_allow_html=True
)


# ==============================
# BOOKING FORM
# ==============================

with st.form("booking_form", clear_on_submit=True):

    st.subheader("Appointment Details")

    parent_name = st.text_input("Parent Name")
    phone = st.text_input("Phone Number")
    child_name = st.text_input("Child Name")

    service = st.selectbox(
        "Select Service",
        [
            "Kids Haircut",
            "Kids Hair Styling",
            "Kids Hair Wash"
        ]
    )

    booking_date = st.date_input(
        "Appointment Date",
        min_value=date.today()
    )

    booking_time = st.time_input(
        "Appointment Time",
        value=time(10, 0)
    )

    visit_type = st.selectbox(
        "Visit Type",
        ["Salon Visit", "Home Visit"]
    )

    submitted = st.form_submit_button(
        "✂️ Book Appointment",
        use_container_width=True
    )

    if submitted:

        if not parent_name or not phone or not child_name:
            st.error("Please complete all required fields.")

        else:

            booking_data = {
                "parent_name": parent_name,
                "phone": phone,
                "child_name": child_name,
                "service": service,
                "booking_date": booking_date.isoformat(),
                "booking_time": booking_time.strftime("%H:%M"),
                "visit_type": visit_type
            }

            try:
                response = requests.post(
                    f"{API_URL}/bookings",
                    json=booking_data,
                    timeout=10
                )

                if response.status_code == 200:
                    result = response.json()

                    st.success(
                        "Booking request submitted successfully!"
                    )

                    st.info(
                        f"Your booking ID is: {result['booking_id']}"
                    )

                    st.write(
                        "The salon will contact you to confirm "
                        "your appointment."
                    )

                else:
                    st.error(f"Booking failed: {response.text}")

            except requests.exceptions.RequestException:
                st.error(
                    "Cannot connect to the salon server. "
                    "Please try again later."
                )


# ==============================
# FOOTER
# ==============================

st.markdown(
    """
    <div class="footer">
        Disney Kids Salon | Making Every Haircut Special ✨
    </div>
    """,
    unsafe_allow_html=True
)
