from flask import Flask, render_template, request, jsonify
import os
import rag_engine   # IMPORTANT

app = Flask(__name__)

# ==============================
# HOME
# ==============================
@app.route("/")
def index():
    return render_template("index.html")


# ==============================
# ADD PDF
# ==============================
@app.route("/add_pdf", methods=["POST"])
def add_pdf():
    file = request.files.get("file")

    if not file:
        return jsonify({"status": "No file uploaded"})

    try:
        rag_engine.add_pdf(file)
        return jsonify({"status": "PDF indexed successfully."})
    except Exception as e:
        print("PDF ERROR:", e)
        return jsonify({"status": "PDF indexing failed."})


# ==============================
# ADD GITHUB
# ==============================
@app.route("/add_github", methods=["POST"])
def add_github():
    data = request.json
    url = data.get("url")

    if not url:
        return jsonify({"status": "No URL provided"})

    try:
        status = rag_engine.add_github(url)
        return jsonify({"status": status})
    except Exception as e:
        print("GITHUB ERROR:", e)
        return jsonify({"status": f"GitHub indexing failed: {str(e)}"})


# ==============================
# ASK QUESTION
# ==============================
@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    question = data.get("question")

    if not question:
        return jsonify({"answer": "No question provided"})

    try:
        answer = rag_engine.query_rag(question)
        return jsonify({"answer": answer})
    except Exception as e:
        print("QUERY ERROR:", e)
        return jsonify({"answer": "Error processing your question."})


if __name__ == "__main__":
    # Disable reloader to prevent restarts when downloading GitHub repos into the data folder
    app.run(debug=True, use_reloader=False, port=5000)