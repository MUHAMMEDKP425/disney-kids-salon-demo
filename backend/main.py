from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
import sqlite3


app = FastAPI(title="Disney Kids Salon Automation")


# --------------------------------------------------
# 1. DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    connection = sqlite3.connect(
        "salon.db",
        timeout=10
    )
    connection.row_factory = sqlite3.Row
    return connection


ACTIVE_STATUSES = (
    "pending",
    "confirmed",
    "in_progress"
)


# --------------------------------------------------
# 2. RESOURCE STATUS HELPERS
# --------------------------------------------------

def refresh_vehicle_status(connection, vehicle_id):

    if vehicle_id is None:
        return

    vehicle = connection.execute("""
        SELECT status
        FROM vehicles
        WHERE id = ?
    """, (vehicle_id,)).fetchone()

    if vehicle is None:
        return

    if vehicle["status"] == "maintenance":
        return

    active_booking = connection.execute("""
        SELECT id
        FROM bookings
        WHERE vehicle_id = ?
        AND status NOT IN ('completed', 'cancelled')
        LIMIT 1
    """, (vehicle_id,)).fetchone()

    new_status = (
        "assigned"
        if active_booking
        else "available"
    )

    connection.execute("""
        UPDATE vehicles
        SET status = ?
        WHERE id = ?
    """, (new_status, vehicle_id))


def refresh_driver_status(connection, driver_id):

    if driver_id is None:
        return

    active_booking = connection.execute("""
        SELECT id
        FROM bookings
        WHERE driver_id = ?
        AND status NOT IN ('completed', 'cancelled')
        LIMIT 1
    """, (driver_id,)).fetchone()

    new_status = (
        "assigned"
        if active_booking
        else "available"
    )

    connection.execute("""
        UPDATE drivers
        SET status = ?
        WHERE id = ?
    """, (new_status, driver_id))


# --------------------------------------------------
# 3. CREATE DATABASE TABLES
# --------------------------------------------------

def create_database():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            child_name TEXT NOT NULL,
            service TEXT NOT NULL,
            booking_date TEXT NOT NULL,
            booking_time TEXT NOT NULL,
            visit_type TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            vehicle_id INTEGER,
            driver_id INTEGER
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_name TEXT NOT NULL,
            plate_number TEXT NOT NULL,
            status TEXT DEFAULT 'available'
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS drivers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            driver_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            status TEXT DEFAULT 'available'
        )
    """)

    # Payment table

    connection.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL UNIQUE,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            payment_status TEXT DEFAULT 'paid',
            paid_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Check existing booking columns

    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(bookings)"
        ).fetchall()
    ]

    if "status" not in columns:
        connection.execute("""
            ALTER TABLE bookings
            ADD COLUMN status TEXT DEFAULT 'pending'
        """)

    if "vehicle_id" not in columns:
        connection.execute("""
            ALTER TABLE bookings
            ADD COLUMN vehicle_id INTEGER
        """)

    if "driver_id" not in columns:
        connection.execute("""
            ALTER TABLE bookings
            ADD COLUMN driver_id INTEGER
        """)

    # Add sample vehicles if none exist

    vehicle_count = connection.execute(
        "SELECT COUNT(*) FROM vehicles"
    ).fetchone()[0]

    if vehicle_count == 0:

        connection.executemany("""
            INSERT INTO vehicles (
                vehicle_name,
                plate_number
            )
            VALUES (?, ?)
        """, [
            ("Salon Car 1", "DUBAI-12345"),
            ("Salon Car 2", "DUBAI-67890")
        ])

    # Add sample drivers if none exist

    driver_count = connection.execute(
        "SELECT COUNT(*) FROM drivers"
    ).fetchone()[0]

    if driver_count == 0:

        connection.executemany("""
            INSERT INTO drivers (
                driver_name,
                phone
            )
            VALUES (?, ?)
        """, [
            ("Driver Ahmed", "0501111111"),
            ("Driver Ali", "0502222222")
        ])

    # Refresh vehicle statuses

    vehicle_ids = connection.execute("""
        SELECT id FROM vehicles
    """).fetchall()

    for row in vehicle_ids:
        refresh_vehicle_status(connection, row["id"])

    # Refresh driver statuses

    driver_ids = connection.execute("""
        SELECT id FROM drivers
    """).fetchall()

    for row in driver_ids:
        refresh_driver_status(connection, row["id"])

    connection.commit()
    connection.close()


create_database()


# --------------------------------------------------
# 4. DATA MODELS
# --------------------------------------------------

class Booking(BaseModel):
    parent_name: str
    phone: str
    child_name: str
    service: str
    booking_date: str
    booking_time: str
    visit_type: str


class BookingAssignment(BaseModel):
    vehicle_id: int
    driver_id: int


class VehicleStatusUpdate(BaseModel):
    status: str


class PaymentCreate(BaseModel):
    payment_method: str


# --------------------------------------------------
# 5. HOME PAGE
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Disney Kids Salon Automation API is running!"
    }


# --------------------------------------------------
# 6. CREATE NEW BOOKING
# --------------------------------------------------

@app.post("/bookings")
def create_booking(booking: Booking):

    connection = get_connection()

    try:

        cursor = connection.execute("""
            INSERT INTO bookings (
                parent_name,
                phone,
                child_name,
                service,
                booking_date,
                booking_time,
                visit_type,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            booking.parent_name,
            booking.phone,
            booking.child_name,
            booking.service,
            booking.booking_date,
            booking.booking_time,
            booking.visit_type,
            "pending"
        ))

        booking_id = cursor.lastrowid

        connection.commit()

        return {
            "message": "Booking created successfully!",
            "booking_id": booking_id,
            "status": "pending"
        }

    finally:
        connection.close()


# --------------------------------------------------
# 7. VIEW ALL BOOKINGS
# --------------------------------------------------

@app.get("/bookings")
def get_bookings():

    connection = get_connection()

    try:

        bookings = [
            dict(row)
            for row in connection.execute("""
                SELECT * FROM bookings
                ORDER BY id DESC
            """).fetchall()
        ]

        return bookings

    finally:
        connection.close()


# --------------------------------------------------
# 8. VIEW ONE BOOKING
# --------------------------------------------------

@app.get("/bookings/{booking_id}")
def get_booking(booking_id: int):

    connection = get_connection()

    try:

        booking = connection.execute("""
            SELECT *
            FROM bookings
            WHERE id = ?
        """, (booking_id,)).fetchone()

        if booking is None:
            raise HTTPException(
                status_code=404,
                detail="Booking not found"
            )

        return dict(booking)

    finally:
        connection.close()


# --------------------------------------------------
# 9. UPDATE BOOKING STATUS
# --------------------------------------------------

@app.patch("/bookings/{booking_id}/status")
def update_booking_status(
    booking_id: int,
    status: str
):

    allowed_statuses = [
        "pending",
        "confirmed",
        "in_progress",
        "completed",
        "cancelled"
    ]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid booking status"
        )

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        booking = connection.execute("""
            SELECT *
            FROM bookings
            WHERE id = ?
        """, (booking_id,)).fetchone()

        if booking is None:
            raise HTTPException(
                status_code=404,
                detail="Booking not found"
            )

        connection.execute("""
            UPDATE bookings
            SET status = ?
            WHERE id = ?
        """, (status, booking_id))

        if status in ["completed", "cancelled"]:

            refresh_vehicle_status(
                connection,
                booking["vehicle_id"]
            )

            refresh_driver_status(
                connection,
                booking["driver_id"]
            )

        connection.commit()

        return {
            "message": "Booking status updated successfully!",
            "booking_id": booking_id,
            "status": status
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# 10. VIEW ALL VEHICLES
# --------------------------------------------------

@app.get("/vehicles")
def get_vehicles():

    connection = get_connection()

    try:

        vehicles = [
            dict(row)
            for row in connection.execute("""
                SELECT * FROM vehicles
            """).fetchall()
        ]

        return vehicles

    finally:
        connection.close()


# --------------------------------------------------
# 11. UPDATE VEHICLE MAINTENANCE STATUS
# --------------------------------------------------

@app.patch("/vehicles/{vehicle_id}/status")
def update_vehicle_status(
    vehicle_id: int,
    update: VehicleStatusUpdate
):

    allowed_statuses = [
        "available",
        "maintenance"
    ]

    if update.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Status must be available or maintenance"
        )

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        vehicle = connection.execute("""
            SELECT *
            FROM vehicles
            WHERE id = ?
        """, (vehicle_id,)).fetchone()

        if vehicle is None:
            raise HTTPException(
                status_code=404,
                detail="Vehicle not found"
            )

        active_booking = connection.execute("""
            SELECT id
            FROM bookings
            WHERE vehicle_id = ?
            AND status NOT IN ('completed', 'cancelled')
            LIMIT 1
        """, (vehicle_id,)).fetchone()

        if active_booking:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Vehicle is assigned to an active booking. "
                    "Complete or cancel that booking first."
                )
            )

        connection.execute("""
            UPDATE vehicles
            SET status = ?
            WHERE id = ?
        """, (update.status, vehicle_id))

        connection.commit()

        return {
            "message": "Vehicle status updated successfully!",
            "vehicle_id": vehicle_id,
            "status": update.status
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# 12. VIEW ALL DRIVERS
# --------------------------------------------------

@app.get("/drivers")
def get_drivers():

    connection = get_connection()

    try:

        drivers = [
            dict(row)
            for row in connection.execute("""
                SELECT * FROM drivers
            """).fetchall()
        ]

        return drivers

    finally:
        connection.close()


# --------------------------------------------------
# 13. ASSIGN VEHICLE AND DRIVER
# --------------------------------------------------

@app.patch("/bookings/{booking_id}/assignment")
def assign_vehicle(
    booking_id: int,
    assignment: BookingAssignment
):

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        booking = connection.execute("""
            SELECT *
            FROM bookings
            WHERE id = ?
        """, (booking_id,)).fetchone()

        if booking is None:
            raise HTTPException(
                status_code=404,
                detail="Booking not found"
            )

        if booking["visit_type"] != "Home Visit":
            raise HTTPException(
                status_code=400,
                detail="Vehicle assignment is only for home visits"
            )

        if booking["status"] in ["completed", "cancelled"]:
            raise HTTPException(
                status_code=400,
                detail="Cannot assign resources to a finished booking"
            )

        vehicle = connection.execute("""
            SELECT *
            FROM vehicles
            WHERE id = ?
        """, (assignment.vehicle_id,)).fetchone()

        driver = connection.execute("""
            SELECT *
            FROM drivers
            WHERE id = ?
        """, (assignment.driver_id,)).fetchone()

        if vehicle is None:
            raise HTTPException(
                status_code=404,
                detail="Vehicle not found"
            )

        if driver is None:
            raise HTTPException(
                status_code=404,
                detail="Driver not found"
            )

        if vehicle["status"] == "maintenance":
            raise HTTPException(
                status_code=400,
                detail="Vehicle is under maintenance"
            )

        vehicle_conflict = connection.execute("""
            SELECT id
            FROM bookings
            WHERE vehicle_id = ?
            AND id != ?
            AND status NOT IN ('completed', 'cancelled')
            LIMIT 1
        """, (
            assignment.vehicle_id,
            booking_id
        )).fetchone()

        if vehicle_conflict:
            raise HTTPException(
                status_code=400,
                detail=(
                    "This vehicle is already assigned "
                    "to another active booking."
                )
            )

        driver_conflict = connection.execute("""
            SELECT id
            FROM bookings
            WHERE driver_id = ?
            AND id != ?
            AND status NOT IN ('completed', 'cancelled')
            LIMIT 1
        """, (
            assignment.driver_id,
            booking_id
        )).fetchone()

        if driver_conflict:
            raise HTTPException(
                status_code=400,
                detail=(
                    "This driver is already assigned "
                    "to another active booking."
                )
            )

        old_vehicle_id = booking["vehicle_id"]
        old_driver_id = booking["driver_id"]

        connection.execute("""
            UPDATE bookings
            SET vehicle_id = ?,
                driver_id = ?
            WHERE id = ?
        """, (
            assignment.vehicle_id,
            assignment.driver_id,
            booking_id
        ))

        if old_vehicle_id != assignment.vehicle_id:

            refresh_vehicle_status(
                connection,
                old_vehicle_id
            )

        if old_driver_id != assignment.driver_id:

            refresh_driver_status(
                connection,
                old_driver_id
            )

        refresh_vehicle_status(
            connection,
            assignment.vehicle_id
        )

        refresh_driver_status(
            connection,
            assignment.driver_id
        )

        connection.commit()

        return {
            "message": "Vehicle and driver assigned successfully!",
            "booking_id": booking_id,
            "vehicle_id": assignment.vehicle_id,
            "driver_id": assignment.driver_id
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# 14. RECORD PAYMENT
# --------------------------------------------------

# DEMO PRICES ONLY. Replace these with salon-approved prices.
SERVICE_PRICES = {
    "Kids Haircut": 50.0,
    "Hair Styling": 70.0,
    "Hair Wash": 30.0
}


@app.post("/bookings/{booking_id}/payment")
def record_payment(booking_id: int, payment: PaymentCreate):

    if payment.payment_method not in ["Cash", "Card"]:
        raise HTTPException(
            status_code=400,
            detail="Payment method must be Cash or Card"
        )

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        booking = connection.execute("""
            SELECT *
            FROM bookings
            WHERE id = ?
        """, (booking_id,)).fetchone()

        if booking is None:
            raise HTTPException(
                status_code=404,
                detail="Booking not found"
            )

        if booking["status"] != "completed":
            raise HTTPException(
                status_code=400,
                detail="Payment can only be recorded for a completed booking"
            )

        existing_payment = connection.execute("""
            SELECT id
            FROM payments
            WHERE booking_id = ?
        """, (booking_id,)).fetchone()

        if existing_payment:
            raise HTTPException(
                status_code=400,
                detail="Payment has already been recorded for this booking"
            )

        amount = SERVICE_PRICES.get(booking["service"])

        if amount is None:
            raise HTTPException(
                status_code=400,
                detail="No demo price is configured for this service"
            )

        connection.execute("""
            INSERT INTO payments (
                booking_id,
                amount,
                payment_method,
                payment_status
            )
            VALUES (?, ?, ?, 'paid')
        """, (
            booking_id,
            amount,
            payment.payment_method
        ))

        connection.commit()

        return {
            "message": "Payment recorded successfully",
            "booking_id": booking_id,
            "amount_aed": amount,
            "payment_method": payment.payment_method,
            "payment_status": "paid"
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# 15. DAILY SALES REPORT
# --------------------------------------------------

@app.get("/reports/daily")
def daily_sales_report(report_date: str = str(date.today())):

    connection = get_connection()

    try:

        payments = [
            dict(row)
            for row in connection.execute("""
                SELECT
                    payments.id AS payment_id,
                    payments.booking_id,
                    bookings.parent_name,
                    bookings.child_name,
                    bookings.service,
                    payments.amount,
                    payments.payment_method,
                    payments.payment_status,
                    payments.paid_at
                FROM payments
                JOIN bookings
                    ON bookings.id = payments.booking_id
                WHERE date(payments.paid_at) = date(?)
                ORDER BY payments.id DESC
            """, (report_date,)).fetchall()
        ]

        total_revenue = sum(
            row["amount"]
            for row in payments
        )

        return {
            "report_date": report_date,
            "total_payments": len(payments),
            "total_revenue_aed": round(total_revenue, 2),
            "payments": payments
        }

    finally:
        connection.close()