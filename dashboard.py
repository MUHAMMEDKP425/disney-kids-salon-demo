import streamlit as st
import requests
import pandas as pd
from datetime import date
from streamlit_autorefresh import st_autorefresh

API_URL = "https://disney-kids-salon-api.onrender.com"

# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="Disney Kids Salon | Owner",
    page_icon="✂️",
    layout="wide"
)

# ==========================================
# PREMIUM BLACK & GOLD THEME
# ==========================================

st.markdown("""
<style>

:root {
    color-scheme: dark !important;
}

html, body, .stApp,
[data-testid="stAppViewContainer"] {
    background: #101010 !important;
    color: #F5F0E8 !important;
}

[data-testid="stHeader"] {
    background: #101010 !important;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* HEADINGS */

h1, h2, h3, h4, h5, h6 {
    color: #D8B878 !important;
    font-family: Georgia, 'Times New Roman', serif !important;
}

p, label,
[data-testid="stWidgetLabel"] p {
    color: #E7DFD5 !important;
}

/* HEADER */

.salon-hero {
    background: linear-gradient(120deg, #191919, #30241F);
    padding: 36px;
    border: 1px solid #80633E;
    border-radius: 18px;
    margin-bottom: 30px;
    position: relative;
    overflow: hidden;
    animation: fadeIn 0.8s ease;
    box-shadow: 0 8px 25px rgba(0,0,0,0.35);
}

.salon-hero h1 {
    color: #F0D49B !important;
    font-size: 2.5rem;
}

.salon-hero p {
    color: #E7DFD5 !important;
}

.hero-label {
    color: #D8B878 !important;
    letter-spacing: 3px;
    font-size: 12px;
    font-weight: bold;
}

.salon-hero:after {
    content: "✂";
    position: absolute;
    right: 45px;
    top: -15px;
    font-size: 130px;
    color: rgba(216,184,120,0.12);
}

/* SECTION LABELS */

.section-label {
    color: #C99B70 !important;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: #202020 !important;
    border: 1px solid #514333 !important;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.2);
    transition: all 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: #D8B878 !important;
    box-shadow: 0 9px 22px rgba(216,184,120,0.12);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] * {
    color: #C8BFB3 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    color: #F0D49B !important;
}

/* FORMS */

[data-testid="stForm"] {
    background: #1C1C1C !important;
    border: 1px solid #514333 !important;
    border-radius: 15px;
    padding: 22px;
}

/* INPUT FIELDS */

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input {
    background: #292929 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #66543D !important;
    border-radius: 9px !important;
    color-scheme: dark !important;
}

/* DROPDOWNS */

div[data-baseweb="select"],
div[data-baseweb="select"] > div {
    background: #292929 !important;
    color: #FFFFFF !important;
    border-radius: 9px !important;
}

div[data-baseweb="select"] > div {
    border: 1px solid #66543D !important;
}

div[data-baseweb="select"] *,
div[data-baseweb="select"] span {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

div[data-baseweb="select"] svg {
    fill: #D8B878 !important;
}

div[data-baseweb="popover"],
div[data-baseweb="popover"] *,
div[data-baseweb="menu"] {
    background: #292929 !important;
    color: #FFFFFF !important;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button,
[data-testid="stDownloadButton"] > button {
    background: #B77B65 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #B77B65 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    transition: all 0.25s ease;
}

.stButton > button *,
.stFormSubmitButton > button *,
[data-testid="stDownloadButton"] > button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    visibility: visible !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #D8B878 !important;
    border-color: #D8B878 !important;
    transform: translateY(-2px);
    box-shadow: 0 5px 14px rgba(216,184,120,0.2);
}

/* ALERT BOXES */

[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    background: #29251F !important;
    color: #F0D49B !important;
    border: 1px solid #80633E !important;
    border-radius: 10px !important;
}

[data-testid="stAlert"] *,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div {
    color: #F0D49B !important;
    -webkit-text-fill-color: #F0D49B !important;
    opacity: 1 !important;
    visibility: visible !important;
}

/* TABLES */

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #202020 !important;
    border: 1px solid #514333 !important;
    border-radius: 12px;
    overflow: hidden;
}

/* DIVIDERS */

hr {
    border-color: #514333 !important;
}

/* ANIMATION */

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* FOOTER */

#MainMenu, footer {
    visibility: hidden;
}


/* ==========================================
   MOTION-INSPIRED POLISH
========================================== */

@keyframes pageEnter {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}

@keyframes heroGlow {
    0%, 100% { background-position: 0% 50%; }
    50%      { background-position: 100% 50%; }
}

@keyframes softPulse {
    0%, 100% { box-shadow: 0 0 0 rgba(216,184,120,0); }
    50%      { box-shadow: 0 0 24px rgba(216,184,120,0.10); }
}

@keyframes buttonShine {
    0%   { background-position: 200% 0; }
    100% { background-position: -200% 0; }
}

.block-container {
    animation: pageEnter 0.65s cubic-bezier(.2,.75,.25,1) both;
}

.salon-hero {
    background: linear-gradient(
        115deg,
        #171717,
        #30241F,
        #211C19,
        #30241F
    ) !important;
    background-size: 240% 240% !important;
    animation: pageEnter 0.7s ease both,
               heroGlow 14s ease infinite !important;
    box-shadow: 0 12px 34px rgba(0,0,0,0.32),
                0 0 28px rgba(216,184,120,0.05);
}

.salon-hero:after {
    transition: transform 0.5s ease, color 0.5s ease;
}

.salon-hero:hover:after {
    transform: rotate(-12deg) scale(1.06);
    color: rgba(216,184,120,0.18);
}

[data-testid="stMetric"],
[data-testid="stForm"],
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    transition: transform 0.28s ease,
                border-color 0.28s ease,
                box-shadow 0.28s ease !important;
}

[data-testid="stMetric"]:hover,
[data-testid="stForm"]:hover {
    transform: translateY(-3px);
    border-color: #B9955C !important;
    box-shadow: 0 12px 28px rgba(0,0,0,0.28),
                0 0 18px rgba(216,184,120,0.07) !important;
}

/* BUTTON SHINE */

.stButton > button,
.stFormSubmitButton > button,
[data-testid="stDownloadButton"] > button {
    background-image: linear-gradient(
        110deg,
        #B77B65 0%,
        #C58B70 42%,
        #D8B878 50%,
        #C58B70 58%,
        #B77B65 100%
    ) !important;
    background-size: 230% 100% !important;
    background-position: 100% 0;
    box-shadow: 0 4px 12px rgba(183,123,101,0.13);
    transition: transform 0.22s ease,
                box-shadow 0.22s ease,
                background-position 0.55s ease !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover,
[data-testid="stDownloadButton"] > button:hover {
    background-position: 0 0;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 20px rgba(216,184,120,0.18) !important;
}

.stButton > button:active,
.stFormSubmitButton > button:active {
    transform: translateY(0) scale(0.985) !important;
}

h2, h3 {
    letter-spacing: 0.2px;
}

[data-testid="stMarkdownContainer"] .section-label {
    display: inline-block;
    padding: 6px 10px;
    border: 1px solid rgba(201,155,112,0.28);
    border-radius: 999px;
    background: rgba(201,155,112,0.07);
}

/* INPUT FOCUS EFFECT */

[data-testid="stTextInput"] input:focus,
[data-testid="stDateInput"] input:focus,
[data-testid="stTimeInput"] input:focus,
div[data-baseweb="select"]:focus-within > div {
    border-color: #D8B878 !important;
    box-shadow: 0 0 0 2px rgba(216,184,120,0.14) !important;
    transition: box-shadow 0.2s ease,
                border-color 0.2s ease;
}

[data-testid="stDataFrame"] {
    border: 1px solid rgba(185,149,92,0.35) !important;
    border-radius: 14px !important;
}

/* REDUCED MOTION SUPPORT */

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# AUTO REFRESH
# ==========================================

st_autorefresh(
    interval=5000,
    key="owner_dashboard_refresh"
)


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="salon-hero">
    <div class="hero-label">SALON MANAGEMENT SYSTEM</div>
    <h1>Disney Kids Salon</h1>
    <p>Welcome to your salon operations dashboard.</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# API FUNCTIONS
# ==========================================

def get_bookings():
    try:
        response = requests.get(
            f"{API_URL}/bookings",
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException:
        st.error("Cannot connect to backend. Is FastAPI running?")
        return []


def get_vehicles():
    try:
        response = requests.get(
            f"{API_URL}/vehicles",
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException:
        st.error("Could not load vehicles.")
        return []


def get_drivers():
    try:
        response = requests.get(
            f"{API_URL}/drivers",
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException:
        st.error("Could not load drivers.")
        return []


# ==========================================
# LOAD DATA
# ==========================================

bookings = get_bookings()
vehicles = get_vehicles()
drivers = get_drivers()


# ==========================================
# BOOKING OVERVIEW
# ==========================================

st.markdown(
    '<div class="section-label">BUSINESS OVERVIEW</div>',
    unsafe_allow_html=True
)

st.header("Booking Overview")

total = len(bookings)

pending = sum(
    1 for b in bookings
    if b.get("status", "").lower() == "pending"
)

confirmed = sum(
    1 for b in bookings
    if b.get("status", "").lower() == "confirmed"
)

completed = sum(
    1 for b in bookings
    if b.get("status", "").lower() == "completed"
)

cancelled = sum(
    1 for b in bookings
    if b.get("status", "").lower() == "cancelled"
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Bookings", total)
col2.metric("Pending", pending)
col3.metric("Confirmed", confirmed)
col4.metric("Completed", completed)

st.caption(f"Cancelled bookings: {cancelled}")


# ==========================================
# CREATE NEW BOOKING
# ==========================================

st.divider()

st.markdown(
    '<div class="section-label">CUSTOMER MANAGEMENT</div>',
    unsafe_allow_html=True
)

st.header("Create New Booking")

with st.form("booking_form"):

    col1, col2 = st.columns(2)

    with col1:
        parent_name = st.text_input("Parent Name")
        phone = st.text_input("Phone Number")
        child_name = st.text_input("Child Name")

        service = st.selectbox(
            "Service",
            [
                "Kids Haircut",
                "Hair Styling",
                "Hair Wash"
            ]
        )

    with col2:
        booking_date = st.date_input("Booking Date")
        booking_time = st.time_input("Booking Time")

        visit_type = st.selectbox(
            "Visit Type",
            [
                "Salon Visit",
                "Home Visit"
            ]
        )

    submitted = st.form_submit_button("Create Booking")

    if submitted:

        if not parent_name or not phone or not child_name:
            st.warning("Please fill in all required fields.")

        else:

            booking_data = {
                "parent_name": parent_name,
                "phone": phone,
                "child_name": child_name,
                "service": service,
                "booking_date": str(booking_date),
                "booking_time": str(booking_time),
                "visit_type": visit_type
            }

            try:
                response = requests.post(
                    f"{API_URL}/bookings",
                    json=booking_data,
                    timeout=5
                )

                if response.status_code == 200:
                    st.success("Booking created successfully!")
                    st.rerun()

                else:
                    st.error(response.text)

            except requests.exceptions.RequestException:
                st.error("Could not connect to backend.")
                # ==========================================
# ALL BOOKINGS
# ==========================================

st.divider()

st.markdown(
    '<div class="section-label">APPOINTMENTS</div>',
    unsafe_allow_html=True
)

st.header("All Bookings")

if st.button("Refresh Bookings"):
    st.rerun()


if bookings:

    vehicle_map = {
        v["id"]: v["vehicle_name"]
        for v in vehicles
    }

    driver_map = {
        d["id"]: d["driver_name"]
        for d in drivers
    }

    df = pd.DataFrame(bookings)

    df["vehicle"] = df["vehicle_id"].map(
        vehicle_map
    ).fillna("Not assigned")

    df["driver"] = df["driver_id"].map(
        driver_map
    ).fillna("Not assigned")

    df = df.drop(
        columns=["vehicle_id", "driver_id"],
        errors="ignore"
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )
    st.download_button(
    label="⬇ Download Bookings (CSV)",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="disney_salon_bookings.csv",
    mime="text/csv",
    key="download_bookings_csv"
    )


    # UPDATE BOOKING STATUS

    st.subheader("Update Booking Status")

    booking_ids = [b["id"] for b in bookings]

    selected_id = st.selectbox(
        "Select Booking ID",
        booking_ids,
        key="status_booking"
    )

    new_status = st.selectbox(
        "New Status",
        [
            "pending",
            "confirmed",
            "completed",
            "cancelled"
        ]
    )

    if st.button("Update Status"):

        try:
            response = requests.patch(
                f"{API_URL}/bookings/{selected_id}/status",
                params={"status": new_status},
                timeout=5
            )

            if response.status_code == 200:
                st.success("Booking status updated!")
                st.rerun()

            else:
                st.error(response.text)

        except requests.exceptions.RequestException:
            st.error("Could not connect to backend.")


    # ======================================
    # ASSIGN VEHICLE AND DRIVER
    # ======================================

    st.divider()

    st.header("Assign Vehicle & Driver")

    assignable_bookings = [
        b for b in bookings
        if b.get("visit_type", "").lower() == "home visit"
        and b.get("status", "").lower()
        not in ["completed", "cancelled"]
    ]

    if assignable_bookings:

        booking_options = {
            b["id"]: b
            for b in assignable_bookings
        }

        selected_booking_id = st.selectbox(
            "Select Home Visit Booking",
            list(booking_options.keys()),
            format_func=lambda booking_id: (
                f"Booking {booking_id} - "
                f"{booking_options[booking_id]['parent_name']} "
                f"({booking_options[booking_id]['booking_date']})"
            ),
            key="assignment_booking"
        )

        selected_booking = booking_options[selected_booking_id]

        current_vehicle_id = selected_booking.get("vehicle_id")
        current_driver_id = selected_booking.get("driver_id")

        available_vehicles = [
            v for v in vehicles
            if v.get("status", "").lower() == "available"
            or v["id"] == current_vehicle_id
        ]

        available_drivers = [
            d for d in drivers
            if d.get("status", "").lower() == "available"
            or d["id"] == current_driver_id
        ]

        if available_vehicles and available_drivers:

            vehicle_options = {
                v["id"]: v["vehicle_name"]
                for v in available_vehicles
            }

            driver_options = {
                d["id"]: d["driver_name"]
                for d in available_drivers
            }

            selected_vehicle_id = st.selectbox(
                "Select Vehicle",
                list(vehicle_options.keys()),
                format_func=lambda vehicle_id: (
                    vehicle_options[vehicle_id]
                ),
                key="assignment_vehicle"
            )

            selected_driver_id = st.selectbox(
                "Select Driver",
                list(driver_options.keys()),
                format_func=lambda driver_id: (
                    driver_options[driver_id]
                ),
                key="assignment_driver"
            )

            if st.button("Assign Vehicle & Driver"):

                assignment_data = {
                    "vehicle_id": selected_vehicle_id,
                    "driver_id": selected_driver_id
                }

                try:
                    response = requests.patch(
                        f"{API_URL}/bookings/{selected_booking_id}/assignment",
                        json=assignment_data,
                        timeout=5
                    )

                    if response.status_code == 200:
                        st.success(
                            "Vehicle and driver assigned successfully!"
                        )
                        st.rerun()

                    else:
                        st.error(response.text)

                except requests.exceptions.RequestException:
                    st.error("Could not connect to backend.")

        else:
            st.warning(
                "No available vehicles or drivers. "
                "Please check their status."
            )

    else:
        st.info("No assignable Home Visit bookings available.")

else:
    st.info("No bookings available yet.")


# ==========================================
# VEHICLE MAINTENANCE
# ==========================================

st.divider()

st.markdown(
    '<div class="section-label">FLEET MANAGEMENT</div>',
    unsafe_allow_html=True
)

st.header("Vehicle Maintenance Management")

if vehicles:

    vehicle_status_map = {
        "available": "Available",
        "assigned": "Assigned",
        "maintenance": "Under Maintenance"
    }

    maintenance_df = pd.DataFrame(vehicles)

    maintenance_df["display_status"] = (
        maintenance_df["status"]
        .str.lower()
        .map(vehicle_status_map)
        .fillna(maintenance_df["status"])
    )

    st.subheader("Vehicle Status Overview")

    st.dataframe(
        maintenance_df[
            [
                "id",
                "vehicle_name",
                "plate_number",
                "display_status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    manageable_vehicles = [
        v for v in vehicles
        if v.get("status", "").lower() != "assigned"
    ]

    if manageable_vehicles:

        vehicle_options = {
            v["id"]: v["vehicle_name"]
            for v in manageable_vehicles
        }

        selected_vehicle_id = st.selectbox(
            "Select Vehicle for Maintenance Update",
            list(vehicle_options.keys()),
            format_func=lambda vehicle_id: (
                vehicle_options[vehicle_id]
            ),
            key="maintenance_vehicle"
        )

        selected_vehicle = next(
            v for v in manageable_vehicles
            if v["id"] == selected_vehicle_id
        )

        current_status = selected_vehicle["status"].lower()

        if current_status == "maintenance":
            new_vehicle_status = "available"
            button_label = "Mark Vehicle as Available"

        else:
            new_vehicle_status = "maintenance"
            button_label = "Mark Vehicle Under Maintenance"

        st.write(
            f"Current Status: **{current_status.capitalize()}**"
        )

        if st.button(button_label):

            try:
                response = requests.patch(
                    f"{API_URL}/vehicles/{selected_vehicle_id}/status",
                    json={"status": new_vehicle_status},
                    timeout=5
                )

                if response.status_code == 200:
                    st.success(
                        "Vehicle status updated successfully!"
                    )
                    st.rerun()

                else:
                    st.error(response.text)

            except requests.exceptions.RequestException:
                st.error("Could not connect to backend.")

    else:
        st.info(
            "All vehicles are currently assigned. "
            "Finish their bookings before changing maintenance status."
        )

else:
    st.info("No vehicles available.")


# ==========================================
# DRIVER MANAGEMENT
# ==========================================

st.divider()

st.markdown(
    '<div class="section-label">TEAM MANAGEMENT</div>',
    unsafe_allow_html=True
)

st.header("Available Drivers")

if drivers:

    driver_df = pd.DataFrame(drivers)

    st.dataframe(
        driver_df,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No drivers available.")
    # ==========================================
# PAYMENT MANAGEMENT
# ==========================================

st.divider()

st.markdown(
    '<div class="section-label">FINANCE</div>',
    unsafe_allow_html=True
)

st.header("Payment Management")

st.caption(
    "Demo prices: Kids Haircut AED 50, "
    "Hair Styling AED 70, Hair Wash AED 30."
)

completed_bookings = [
    b for b in bookings
    if b.get("status", "").lower() == "completed"
]

if completed_bookings:

    payment_booking_options = {
        b["id"]: b
        for b in completed_bookings
    }

    selected_payment_booking_id = st.selectbox(
        "Select Completed Booking",
        list(payment_booking_options.keys()),
        format_func=lambda booking_id: (
            f"Booking {booking_id} - "
            f"{payment_booking_options[booking_id].get('parent_name', 'Customer')} "
            f"({payment_booking_options[booking_id].get('service', 'Service')})"
        ),
        key="payment_booking"
    )

    payment_method = st.selectbox(
        "Payment Method",
        ["Cash", "Card"],
        key="payment_method"
    )

    if st.button(
        "Record Payment",
        key="record_payment_button"
    ):

        try:
            payment_response = requests.post(
                f"{API_URL}/bookings/{selected_payment_booking_id}/payment",
                json={"payment_method": payment_method},
                timeout=5
            )

            if payment_response.status_code == 200:

                payment_result = payment_response.json()

                st.success(
                    f"Payment recorded: "
                    f"AED {payment_result.get('amount_aed', 0)} "
                    f"by {payment_result.get('payment_method', payment_method)}."
                )

                st.rerun()

            else:

                try:
                    error_detail = payment_response.json().get(
                        "detail",
                        payment_response.text
                    )

                except ValueError:
                    error_detail = payment_response.text

                st.error(
                    f"Payment not recorded: {error_detail}"
                )

        except requests.exceptions.RequestException:
            st.error("Could not connect to backend.")

else:
    st.info("No completed bookings available for payment yet.")


# ==========================================
# DAILY SALES REPORT
# ==========================================

st.divider()

st.markdown(
    '<div class="section-label">BUSINESS PERFORMANCE</div>',
    unsafe_allow_html=True
)

st.header("Daily Sales Report")

report_date = st.date_input(
    "Select Report Date",
    value=date.today(),
    key="daily_report_date"
)

try:

    report_response = requests.get(
        f"{API_URL}/reports/daily",
        params={
            "report_date": str(report_date)
        },
        timeout=5
    )

    report_response.raise_for_status()

    report_data = report_response.json()

    report_col1, report_col2 = st.columns(2)

    report_col1.metric(
        "Payments Recorded",
        report_data.get("total_payments", 0)
    )

    report_col2.metric(
        "Total Revenue",
        f"AED {report_data.get('total_revenue_aed', 0):,.2f}"
    )

    report_payments = report_data.get("payments", [])

    if report_payments:

        report_df = pd.DataFrame(report_payments)

        st.subheader("Payment Details")

        st.dataframe(
            report_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No payments recorded for this date.")

except requests.exceptions.RequestException:
    st.error(
        "Could not load the daily sales report. "
        "Check that FastAPI is running."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#B9AA96;
    padding:15px;
    font-size:0.82rem;
">
    DISNEY KIDS SALON · OWNER MANAGEMENT DASHBOARD
</div>
""", unsafe_allow_html=True)
