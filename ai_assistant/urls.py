from django.urls import path
from . import views

app_name = "ai_assistant"

urlpatterns = [
    path("", views.ai_home, name="home"),

    path("summarize/", views.summarize_list, name="summarize_list"),
    path("summarize/<int:pk>/", views.summarize_note, name="summarize_note"),

    path("chat/", views.chat_list, name="chat_list"),
    path("chat/new/", views.chat_new, name="chat_new"),
    path("chat/<int:pk>/", views.chat_detail, name="chat_detail"),
    path("chat/<int:pk>/delete/", views.chat_delete, name="chat_delete"),
]
