from flask import Blueprint, flash, redirect, render_template, session, url_for
from models.notification import Notification

notification_bp = Blueprint("notification", __name__, url_prefix="/notifications")



@notification_bp.route("/", methods=["GET"])
def notifications_page():
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    user_id = session["user_id"]

    Notification.create_due_today_reminders(user_id)

    notifications = Notification.get_for_user(user_id)

    return render_template(
        "notifications.html",
        notifications=notifications,
    )



@notification_bp.route("/read/<int:notification_id>", methods=["POST"])
def mark_read(notification_id):
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    Notification.mark_read(notification_id, session["user_id"])
    return redirect(url_for("notification.notifications_page"))


@notification_bp.route("/read-all", methods=["POST"])
def mark_all_read():
    if "user_id" not in session:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.auth_page"))

    Notification.mark_all_read(session["user_id"])
    flash("All notifications marked as read.", "success")
    return redirect(url_for("notification.notifications_page"))