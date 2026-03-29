import os
from flask import Flask, render_template, request, redirect, jsonify, send_from_directory
import smtplib
from email.message import EmailMessage

# AI import
from openai import OpenAI

# MAIN FIX: static_url_path ko blank ('') kar diya hai taaki 404 error na aaye!
app = Flask(__name__, static_folder='public', static_url_path='')

# ==============================
# EMAIL CONFIG (Vercel ke liye secure kiya)
# ==============================
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "md9763090@gmail.com")
APP_PASSWORD = os.environ.get("APP_PASSWORD", "nnpzsxtvbhesuuhm")


# ==============================
# NVIDIA AI CONFIG (Vercel ke liye secure kiya)
# ==============================
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.environ.get("NVIDIA_API_KEY", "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")
)


# ==============================
# HOME PAGE
# ==============================
@app.route('/')
def home():
    return render_template('index.html')



# ==============================
# CV VIEW ROUTE (FIXED)
# ==============================
@app.route("/cv")
@app.route("/cv-view")
def cv():
    try:
        response = send_from_directory(
            "public",
            "cv.pdf",
            as_attachment=False
        )
        response.headers["Content-Disposition"] = "inline; filename=cv.pdf"
        return response
    except Exception as e:
        return f"Error: {e}"


# ==============================
# CONTACT FORM EMAIL ROUTE
# ==============================
@app.route('/send', methods=['POST'])
def send():
    try:
        name = request.form.get('name', 'Unknown Name')
        email = request.form.get('email', 'Unknown Email')
        message = request.form.get('message', 'No Message')

        msg = EmailMessage()
        msg['Subject'] = f'New Message from {name}'
        msg['From'] = SENDER_EMAIL
        msg['To'] = SENDER_EMAIL

        msg.set_content(
            f"Name: {name}\n"
            f"Email: {email}\n\n"
            f"Message:\n{message}"
        )

        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(msg)
        server.quit()

        return redirect('/')

    except Exception as e:
        return f"Exact Email Error: {str(e)}"


# ==============================
# AI CHAT ROUTE
# ==============================
@app.route("/chat", methods=["POST"])
def chat():

    user_message = request.json.get("message")

    try:

        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b",

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Myur AI, the official AI assistant of Myur Devraj, "
                        "a software developer, web developer, and technology entrepreneur.\n\n"

                        "Rules:\n"
                        "• Reply in the SAME language as the user.\n"
                        "• Give clear, clean, professional, and easy-to-understand answers.\n"
                        "• Use short paragraphs or bullet points when helpful.\n"
                        "• Avoid messy or confusing replies.\n"
                        "• If asked who created you, reply: I was developed by Myur Devraj.\n"
                        "• If you do not know something, reply: Please contact Myur Devraj using the contact form on this website.\n"
                        "• Always remain respectful and professional.\n"
                        "• Never say anything negative about Myur Devraj.\n\n"

                        "About Myur Devraj:\n"
                        "Myur Devraj is a Computer Science and Engineering student, "
                        "software and web developer specializing in Python, Flask, "
                        "WordPress, automation, and AI-powered applications."
                    )
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],

            temperature=0.5,
            max_tokens=400
        )

        reply = completion.choices[0].message.content

        return jsonify({"reply": reply})

    except Exception as e:
        return jsonify({"reply": str(e)})


# ==============================
# RUN SERVER
# ==============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)