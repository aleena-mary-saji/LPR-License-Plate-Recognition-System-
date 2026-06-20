import base64
import os
import uuid

from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, current_app
)
from flask_login import login_required, current_user

from extensions import db
from models import PlateRecord
from detection import run_detection, ModelNotFoundError

main_bp = Blueprint("main", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    recent = (
        PlateRecord.query.filter_by(user_id=current_user.id)
        .order_by(PlateRecord.created_at.desc())
        .limit(5)
        .all()
    )
    total = PlateRecord.query.filter_by(user_id=current_user.id).count()
    return render_template("dashboard.html", recent=recent, total=total)


@main_bp.route("/capture")
@login_required
def capture():
    return render_template("capture.html")


@main_bp.route("/upload", methods=["POST"])
@login_required
def upload():
    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)

    filename = None
    source_type = "upload"

    uploaded_file = request.files.get("file")
    image_data = request.form.get("image_data")

    if uploaded_file and uploaded_file.filename:
        if not allowed_file(uploaded_file.filename):
            flash("Unsupported file type. Please use JPG or PNG.", "error")
            return redirect(url_for("main.capture"))
        ext = uploaded_file.filename.rsplit(".", 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        uploaded_file.save(os.path.join(upload_dir, filename))

    elif image_data:
        source_type = "camera"
        try:
            header, encoded = image_data.split(",", 1)
            binary = base64.b64decode(encoded)
        except (ValueError, base64.binascii.Error):
            flash("Could not read the captured image. Please try again.", "error")
            return redirect(url_for("main.capture"))

        filename = f"{uuid.uuid4().hex}.jpg"
        with open(os.path.join(upload_dir, filename), "wb") as f:
            f.write(binary)

    else:
        flash("Please capture a photo or choose a file to upload.", "error")
        return redirect(url_for("main.capture"))

    source_path = os.path.join(upload_dir, filename)

    try:
        result = run_detection(
            source_path, upload_dir, model_path=current_app.config["MODEL_PATH"]
        )
    except ModelNotFoundError:
        flash(
            "The ANPR model isn't set up yet - place your trained YOLO "
            "weights at models/best.pt.",
            "error",
        )
        return redirect(url_for("main.capture"))
    except Exception as exc:
        flash(f"Couldn't process that image: {exc}", "error")
        return redirect(url_for("main.capture"))

    saved_records = []
    for plate_text in result["plates"]:
        record = PlateRecord(
            user_id=current_user.id,
            plate_number=plate_text,
            source_image=filename,
            annotated_image=os.path.basename(result["annotated_path"]),
            source_type=source_type,
        )
        db.session.add(record)
        saved_records.append(record)

    if saved_records:
        db.session.commit()

    return render_template(
        "result.html",
        records=saved_records,
        annotated_image=os.path.basename(result["annotated_path"]),
    )


@main_bp.route("/history")
@login_required
def history():
    records = (
        PlateRecord.query.filter_by(user_id=current_user.id)
        .order_by(PlateRecord.created_at.desc())
        .all()
    )
    return render_template("history.html", records=records)
