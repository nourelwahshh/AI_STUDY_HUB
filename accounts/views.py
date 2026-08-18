from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from core.models import ActivityLog
from .forms import RegisterForm, LoginForm, ProfileUpdateForm, UserUpdateForm, ResendVerificationForm
from .models import Profile


def _send_verification_email(request, user, profile):
    verify_url = request.build_absolute_uri(
        reverse("accounts:verify_email", args=[profile.verification_token])
    )
    send_mail(
        subject="Verify your AI Study Hub account",
        message=f"Hi {user.first_name}, please verify your email by clicking: {verify_url}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            profile = user.profile

            # send verification email (console backend in dev)
            _send_verification_email(request, user, profile)

            messages.success(request, "Account created! Check your email to verify your account, then log in.")
            return redirect("accounts:login")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    if request.method == "POST":
        # Check unverified accounts first, since AuthenticationForm will just
        # report "invalid login" for inactive users and hide the real reason.
        username = request.POST.get("username")
        candidate = User.objects.filter(username=username).first()
        if candidate and not candidate.is_active:
            profile = getattr(candidate, "profile", None)
            if profile and not profile.is_email_verified:
                messages.error(
                    request,
                    "Your email isn't verified yet. Please check your inbox for the verification link, "
                    "or use the resend link below.",
                )
                return render(request, "accounts/login.html", {"form": LoginForm(), "unverified": True})

        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                return redirect("dashboard:home")
        messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, "accounts/login.html", {"form": form})


def resend_verification_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    if request.method == "POST":
        form = ResendVerificationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            user = User.objects.filter(email=email, is_active=False).first()
            if user and hasattr(user, "profile") and not user.profile.is_email_verified:
                _send_verification_email(request, user, user.profile)
            # Same message whether or not the email exists, so we don't leak account info.
            messages.success(request, "If that email needs verification, we've sent a new link.")
            return redirect("accounts:login")
    else:
        form = ResendVerificationForm()

    return render(request, "accounts/resend_verification.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("accounts:login")


@login_required
def profile_view(request):
    profile = request.user.profile

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            ActivityLog.log(request.user, "profile_updated", "Updated profile information")
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(request, "accounts/profile.html", {
        "user_form": user_form,
        "profile_form": profile_form,
        "profile": profile,
    })


def verify_email(request, token):
    profile = get_object_or_404(Profile, verification_token=token)
    profile.is_email_verified = True
    profile.save()

    user = profile.user
    if not user.is_active:
        user.is_active = True
        user.save()

    messages.success(request, "Email verified successfully! You can now log in.")
    return redirect("accounts:login")
