"""Doctors and appointments for patients.

Requirements covered: FR-09, FR-10, FR-11, FR-12, FR-30, FR-31, FR-33, NFR-12.
Follows the activity diagram and sequence diagram "Patient Books Appointment".
"""
import sqlite3
from datetime import date, datetime, timedelta

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, url_for)

from auth import role_required
from db import get_db
from patient import current_patient

bp = Blueprint("appointments", __name__)

# 30-minute slots, with a lunch break from 12:00 to 13:00
SLOTS = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30",
         "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "16:00", "16:30"]
MAX_DAYS_AHEAD = 60


# ---------- helpers ----------
def parse_date(text):
    """Return a valid booking date (not past, within 60 days) or None."""
    try:
        d = datetime.strptime(text or "", "%Y-%m-%d").date()
    except ValueError:
        return None
    today = date.today()
    if d < today or d > today + timedelta(days=MAX_DAYS_AHEAD):
        return None
    return d


def free_slots(db, doctor_id, appt_date):
    """Sequence diagram steps 8-10: which slots are still free for this doctor and date."""
    booked = {row["time_slot"] for row in db.execute(
        "SELECT time_slot FROM appointments "
        "WHERE doctor_id = ? AND appt_date = ? AND status = 'booked'",
        (doctor_id, appt_date.isoformat()))}
    slots = [s for s in SLOTS if s not in booked]
    if appt_date == date.today():                    # today: hide times already gone
        now = datetime.now().strftime("%H:%M")
        slots = [s for s in slots if s > now]
    return slots


def get_doctor(db, doctor_id):
    return db.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,)).fetchone()


def own_appointment(db, appt_id, patient_id):
    """FR-33: a patient can only reach their own appointments."""
    row = db.execute(
        "SELECT a.*, d.full_name AS doctor, d.specialty FROM appointments a "
        "JOIN doctors d ON d.id = a.doctor_id WHERE a.id = ? AND a.patient_id = ?",
        (appt_id, patient_id)).fetchone()
    if row is None:
        abort(404)
    return row


def date_limits():
    today = date.today()
    return today.isoformat(), (today + timedelta(days=MAX_DAYS_AHEAD)).isoformat()


# ---------- FR-30: browse doctors ----------
@bp.route("/doctors")
@role_required("patient")
def doctors():
    db = get_db()
    specialty = request.args.get("specialty", "").strip()
    if specialty:
        rows = db.execute("SELECT * FROM doctors WHERE specialty = ? ORDER BY full_name",
                          (specialty,)).fetchall()
    else:
        rows = db.execute("SELECT * FROM doctors ORDER BY specialty, full_name").fetchall()
    specialties = [r["specialty"] for r in db.execute(
        "SELECT DISTINCT specialty FROM doctors ORDER BY specialty")]
    return render_template("doctors.html", doctors=rows, specialties=specialties, selected=specialty)


# ---------- FR-09, FR-10: book an appointment ----------
@bp.route("/appointments/book", methods=("GET", "POST"))
@role_required("patient")
def book():
    db = get_db()
    patient = current_patient()
    all_doctors = db.execute("SELECT * FROM doctors ORDER BY specialty, full_name").fetchall()

    if request.method == "POST":                      # steps 15-24: confirm the chosen slot
        doctor_id = request.form.get("doctor_id", type=int)
        appt_date = parse_date(request.form.get("date"))
        slot = request.form.get("slot", "")
        doctor = get_doctor(db, doctor_id) if doctor_id else None

        if doctor is None or appt_date is None or slot not in SLOTS:
            flash("Please choose a doctor, a valid date and a time slot.", "error")
            return redirect(url_for("appointments.book"))

        if slot not in free_slots(db, doctor["id"], appt_date):        # step 17: still free?
            flash("Sorry, that slot was just taken. Please choose another.", "error")
            return redirect(url_for("appointments.book", doctor_id=doctor["id"],
                                    date=appt_date.isoformat()))
        try:
            db.execute(
                "INSERT INTO appointments (patient_id, doctor_id, appt_date, time_slot, status) "
                "VALUES (?, ?, ?, ?, 'booked')",
                (patient["id"], doctor["id"], appt_date.isoformat(), slot))
            db.commit()
        except sqlite3.IntegrityError:                # two people clicked at the same moment
            db.rollback()
            flash("Sorry, that slot was just taken. Please choose another.", "error")
            return redirect(url_for("appointments.book", doctor_id=doctor["id"],
                                    date=appt_date.isoformat()))
        flash(f"Appointment confirmed with {doctor['full_name']} on "
              f"{appt_date.isoformat()} at {slot}.", "success")
        return redirect(url_for("appointments.my_appointments"))

    # GET: steps 7-14 - choose doctor and date, then see free slots
    doctor_id = request.args.get("doctor_id", type=int)
    date_text = request.args.get("date", "")
    doctor = get_doctor(db, doctor_id) if doctor_id else None
    appt_date = parse_date(date_text) if date_text else None
    slots = None
    if doctor and date_text:
        if appt_date is None:
            flash(f"Please choose a date from today up to {MAX_DAYS_AHEAD} days ahead.", "error")
        else:
            slots = free_slots(db, doctor["id"], appt_date)
    min_date, max_date = date_limits()
    return render_template("book.html", doctors=all_doctors, doctor=doctor, date_text=date_text,
                           slots=slots, min_date=min_date, max_date=max_date)


# ---------- appointment list ----------
@bp.route("/appointments")
@role_required("patient")
def my_appointments():
    db = get_db()
    patient = current_patient()
    rows = db.execute(
        "SELECT a.id, a.appt_date, a.time_slot, a.status, d.full_name AS doctor, d.specialty "
        "FROM appointments a JOIN doctors d ON d.id = a.doctor_id "
        "WHERE a.patient_id = ? ORDER BY a.appt_date DESC, a.time_slot DESC",
        (patient["id"],)).fetchall()
    today = date.today().isoformat()
    upcoming = sorted([r for r in rows if r["status"] == "booked" and r["appt_date"] >= today],
                      key=lambda r: (r["appt_date"], r["time_slot"]))
    history = [r for r in rows if r not in upcoming]
    return render_template("my_appointments.html", upcoming=upcoming, history=history)


# ---------- FR-11 / FR-31: cancel ----------
@bp.route("/appointments/<int:appt_id>/cancel", methods=("POST",))
@role_required("patient")
def cancel(appt_id):
    db = get_db()
    appt = own_appointment(db, appt_id, current_patient()["id"])
    if appt["status"] != "booked" or appt["appt_date"] < date.today().isoformat():
        flash("Only upcoming booked appointments can be cancelled.", "error")
    else:
        db.execute("UPDATE appointments SET status = 'cancelled' WHERE id = ?", (appt_id,))
        db.commit()                                   # the slot is free again
        flash("Appointment cancelled.", "success")
    return redirect(url_for("appointments.my_appointments"))


# ---------- FR-12 / FR-31: reschedule ----------
@bp.route("/appointments/<int:appt_id>/reschedule", methods=("GET", "POST"))
@role_required("patient")
def reschedule(appt_id):
    db = get_db()
    appt = own_appointment(db, appt_id, current_patient()["id"])
    if appt["status"] != "booked" or appt["appt_date"] < date.today().isoformat():
        flash("Only upcoming booked appointments can be rescheduled.", "error")
        return redirect(url_for("appointments.my_appointments"))

    if request.method == "POST":
        appt_date = parse_date(request.form.get("date"))
        slot = request.form.get("slot", "")
        if appt_date is None or slot not in SLOTS:
            flash("Please choose a valid date and time slot.", "error")
            return redirect(url_for("appointments.reschedule", appt_id=appt_id))
        if slot not in free_slots(db, appt["doctor_id"], appt_date):
            flash("Sorry, that slot is not available. Please choose another.", "error")
            return redirect(url_for("appointments.reschedule", appt_id=appt_id,
                                    date=appt_date.isoformat()))
        try:
            db.execute("UPDATE appointments SET appt_date = ?, time_slot = ? WHERE id = ?",
                       (appt_date.isoformat(), slot, appt_id))
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            flash("Sorry, that slot was just taken. Please choose another.", "error")
            return redirect(url_for("appointments.reschedule", appt_id=appt_id,
                                    date=appt_date.isoformat()))
        flash(f"Appointment moved to {appt_date.isoformat()} at {slot}.", "success")
        return redirect(url_for("appointments.my_appointments"))

    date_text = request.args.get("date", "")
    appt_date = parse_date(date_text) if date_text else None
    slots = None
    if date_text:
        if appt_date is None:
            flash(f"Please choose a date from today up to {MAX_DAYS_AHEAD} days ahead.", "error")
        else:
            slots = free_slots(db, appt["doctor_id"], appt_date)
    min_date, max_date = date_limits()
    return render_template("reschedule.html", appt=appt, date_text=date_text, slots=slots,
                           min_date=min_date, max_date=max_date)
