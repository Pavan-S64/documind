from django.urls import path
from . import views

urlpatterns = [
    path("", views.chat_workspace_view, name="chat_workspace"),
    path("new/", views.create_session_view, name="create_chat_session"),
    path("<int:session_id>/", views.chat_workspace_view, name="chat_session"),
    path("<int:session_id>/send/", views.send_message_view, name="send_chat_message"),
    path("<int:session_id>/delete/", views.delete_session_view, name="delete_chat_session"),
]