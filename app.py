import os
import google.generativeai as genai
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template

# Load environment variables from .env file
load_dotenv()

# --- Flask App Setup ---
app = Flask(__name__)

# Configure the generative AI client
try:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment variables. Please set it in .env")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')
    print("✅ AI model configured successfully.")
except Exception as e:
    print(f"❌ Error configuring AI model: {e}")
    model = None


def explain_code_snippet(code_snippet):
    """Sends the code snippet to the Gemini API and returns the explanation"""
    if not model:
        return "Error: AI model is not configured."

    prompt = f"""Explain the following code snippet. Be clear, concise, and focus on its purpose and key functionalities. 
    Assume the reader is a computer science student.

    Code:
    {code_snippet}
    Explanation:"""

    try:
        response = model.generate_content(prompt)
        if hasattr(response, 'text') and response.text.strip():
            return response.text
        else:
            print("⚠️ Warning: AI response might be empty or blocked")
            return "Could not get explanation (Response might be blocked or empty)"
    except Exception as e:
        print(f"❌ Error calling Gemini API: {e}")
        return f"Error generating explanation: {e}"


# --- Flask routes ---
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/explain', methods=['POST'])
def handle_explain():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400

    data = request.get_json()
    code = data.get('code')

    if not code:
        return jsonify({"error": "No code snippet provided"}), 400

    print(f"\n📥 Received code snippet:\n{code[:200]}...")
    explanation = explain_code_snippet(code)
    print(f"📤 Sending explanation:\n{explanation[:200]}...")

    return jsonify({"explanation": explanation})


if __name__ == "__main__":
    app.run(debug=True, port=5000, host='0.0.0.0')
