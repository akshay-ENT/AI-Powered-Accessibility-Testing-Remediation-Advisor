"""Small demo Flask app with intentionally seeded WCAG accessibility violations.

Used as a target for the crawler + axe-core + vision LLM audit pipeline.
Run with:
    python demo_app/app.py
"""
from __future__ import annotations

from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/products")
def products():
    return render_template("products.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
