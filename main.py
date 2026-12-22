from flask import Flask, render_template, request, session, jsonify
import google.generativeai as genai

app = Flask(__name__)
app.secret_key = "sanjana_secret_key"

# ✅ Configure Gemini API key
genai.configure(api_key="AIzaSyDDYa8-kSAlfeNh4WAhkO6xW6-7ocHrOuI")

# ✅ Use Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")

@app.route("/")
def home():
    # Clear chat for a new session
    session["chat"] = []
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    try:
        # ✅ Accept both “message” and “question” from frontend
        data = request.get_json()
        user_input = (data.get("message") or data.get("question") or "").strip()

        if not user_input:
            return jsonify({"answer": "⚠ Please type something first."})

        chat_history = session.get("chat", [])

        # Include last few messages for context
        context = "Previous conversation:\n"
        for msg in chat_history[-3:]:
            context += f"You: {msg['user']}\nFashion Advisor: {msg['bot']}\n"

        context += f"\nNow the user asked: {user_input}\n"
        context += "Answer politely in under 20 words, related to fashion."

        # ✅ Keywords to check if fashion-related
        keywords = [
            "fashion", "style", "dress", "outfit", "makeup", "trend", "color", 
            "clothes", "jeans", "top", "shirt", "skirt", "saree", "salwar", 
            "design", "wear", "accessory", "zara", "heels", "look", "fabric"
        ]

        if not any(k in user_input.lower() for k in keywords):
            bot_reply = "❌ Sorry! This question isn’t related to fashion, so I can’t answer that."
        else:
            # ✅ Generate response from Gemini
            response = model.generate_content(context)
            bot_reply = response.text.strip() if response and response.text else "⚠ No reply from AI."

        # ✅ Limit to 200 words
        words = bot_reply.split()
        if len(words) > 200:
            bot_reply = " ".join(words[:200]) + "..."

        # ✅ Save chat history
        chat_history.append({"user": user_input, "bot": bot_reply})
        session["chat"] = chat_history

        return jsonify({"answer": bot_reply})

    except Exception as e:
        return jsonify({"answer": f"⚠ Something went wrong: {e}"})


if __name__ == "__main__":
    app.run(debug=True)