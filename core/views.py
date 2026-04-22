from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST

import json
import requests

from django.conf import settings
from .models import Profile

try:
    from .models import Message
except:
    Message = None

# Load API key from settings.py
GROQ_API_KEY = settings.GROQ_API_KEY
GROQ_MODEL = "llama-3.1-8b-instant"

def home_view(request):
    return render(request, "home.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, "login.html")


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        if not username or not email or not password:
            messages.error(request, "Please fill all fields.")
            return render(request, "signup.html")

        if password != password2:
            messages.error(request, "Passwords do not match.")
            return render(request, "signup.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, "signup.html")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, "signup.html")

        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return redirect("dashboard")

    return render(request, "signup.html")

@login_required
def dashboard_view(request):
    return render(request, "dashboard.html")


@login_required
def profile_view(request):
    profile = get_object_or_404(Profile, user=request.user)
    return render(request, "profile.html", {"profile": profile})


@login_required
def edit_profile(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()

        if username:
            user.username = username
        if email:
            user.email = email
        user.save()

        if "photo" in request.FILES:
            profile.photo = request.FILES["photo"]
        profile.save()

        messages.success(request, "Profile updated successfully!")
        return redirect("edit-profile")

    return render(request, "profile_edit.html", {"profile": profile})

# CHATBOT PAGE
@login_required
def chatbot_view(request):
    return render(request, "index.html")

# CHATBOT API (GROQ)
@login_required
@require_POST
def chatbot_api(request):
    if not GROQ_API_KEY:
        return JsonResponse({"reply": "GROQ API key is missing."}, status=500)

    try:
        data = json.loads(request.body.decode("utf-8"))
        user_message = data.get("message", "").strip()
    except:
        return HttpResponseBadRequest("Invalid JSON")

    if not user_message:
        return JsonResponse({"reply": "Please type something."})

    # Load previous messages
    history = []
    if Message:
        for m in Message.objects.filter(user=request.user).order_by("timestamp"):
            role = "assistant" if m.role == "bot" else "user"
            history.append({"role": role, "content": m.text})

    history.append({"role": "user", "content": user_message})

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": history,
        "temperature": 0.7
    }

    try:
        r = requests.post(url, json=payload, headers=headers)
        print("Groq Response:", r.text)

        data = r.json()

        # Handle API errors
        if "error" in data:
            return JsonResponse({"reply": "Groq API Error: " + data["error"]["message"]})

        bot_reply = data["choices"][0]["message"]["content"]

    except Exception as e:
        print("❌ ERROR:", e)
        return JsonResponse({"reply": "I'm having trouble responding right now."})

    # Save messages
    if Message:
        Message.objects.create(user=request.user, role="user", text=user_message)
        Message.objects.create(user=request.user, role="bot", text=bot_reply)
        
    return JsonResponse({"reply": bot_reply})


# Chat history loader
@login_required
def chat_history(request):
    if Message is None:
        return JsonResponse({"history": []})

    messages = Message.objects.filter(user=request.user).order_by("timestamp")
    return JsonResponse({
        "history": [{"sender": m.role, "message": m.text} for m in messages]
    })

# CLEAR CHAT HISTORY
@login_required
@require_POST
def clear_chat(request):
    if Message:
        Message.objects.filter(user=request.user).delete()
    return JsonResponse({"status": "ok"})

def logout_view(request):
    logout(request)
    return redirect("login")
