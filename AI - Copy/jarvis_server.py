from flask import Flask, request, jsonify
from ai import Jarvis  # import your AI class

app = Flask(__name__)
assistant = Jarvis()

# YOUR SECRET PASSWORD (CHANGE THIS)
API_KEY = "MY_SUPER_SECRET_KEY"

@app.post("/jarvis")
def jarvis_endpoint():
    # Authorization header check
    auth = request.headers.get("Authorization", "")
    if auth != API_KEY:
        return jsonify({"error": "Unauthorized"}), 401
    
    # Get user input
    data = request.get_json(force=True)
    text = data.get("text", "")
    if not text:
        return jsonify({"error": "No input provided"}), 400

    # Process and respond
    response = assistant.handle_input(text)
    return jsonify({"reply": "done"}), 200  # Jarvis speaks himself

if __name__ == "__main__":
    app.run(port=5000)
