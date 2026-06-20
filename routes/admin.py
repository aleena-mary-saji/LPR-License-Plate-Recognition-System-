from functools import wraps

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import User, PlateRecord

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    @wraps(f)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            flash("Admin access is required for that page.", "error")
            return redirect(url_for("main.dashboard"))
        return f(*args, **kwargs)
    return wrapper


@admin_bp.route("/")
@admin_required
def dashboard():
    user_count = User.query.count()
    record_count = PlateRecord.query.count()
    recent_records = (
        PlateRecord.query.order_by(PlateRecord.created_at.desc()).limit(8).all()
    )
    return render_template(
        "admin_dashboard.html",
        user_count=user_count,
        record_count=record_count,
        recent_records=recent_records,
    )


@admin_bp.route("/users")
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin_users.html", users=all_users)


@admin_bp.route("/users/<int:user_id>/toggle-role", methods=["POST"])
@admin_required
def toggle_role(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You can't change your own role.", "error")
        return redirect(url_for("admin.users"))

    user.role = "user" if user.is_admin else "admin"
    db.session.commit()
    flash(f"{user.username}'s role is now {user.role}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You can't delete your own account.", "error")
        return redirect(url_for("admin.users"))

    db.session.delete(user)
    db.session.commit()
    flash(f"{user.username} was deleted.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/records")
@admin_required
def records():
    all_records = PlateRecord.query.order_by(PlateRecord.created_at.desc()).all()
    return render_template("admin_records.html", records=all_records)


@admin_bp.route("/records/<int:record_id>/delete", methods=["POST"])
@admin_required
def delete_record(record_id):
    record = PlateRecord.query.get_or_404(record_id)
    db.session.delete(record)
    db.session.commit()
    flash("Record deleted.", "success")
    return redirect(url_for("admin.records"))
