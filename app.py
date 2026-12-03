from flask import Flask, redirect
from controllers.board_controller import board_bp
from controllers.task_controller import task_bp

app = Flask(__name__)

app.register_blueprint(board_bp)
app.register_blueprint(task_bp)


@app.route("/")
def home():
    return redirect("/board/")


if __name__ == "__main__":
    app.run(debug=True)
