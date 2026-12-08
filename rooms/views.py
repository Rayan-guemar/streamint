import secrets
import threading
from typing import cast

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files import File
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from videos.models import Video
from videos.services import save_uploaded_video
from videos.tasks import task_process_video

from .models import StreamSession
from .services import create_session


# Create your views here.
@login_required
def render_landing(request):
    user = request.user
    videos = Video.objects.filter(owner=user)
    context = {"videos": videos}
    return render(request, "rooms/index.html", context)


@login_required
def create_room(request):
    if request.method != "POST":
        return HttpResponse("Méthode non autorisée.", status=405)

    user = request.user

    pk_video = request.POST.get("pk_video")

    if pk_video:
        video = get_object_or_404(Video, pk=pk_video)

        session = create_session(video=video, host=user)
        return redirect("detail", session.code)

    video_file = cast(File, request.FILES.get("video_file"))

    if video_file:

        video = save_uploaded_video(video_file, user)

        task_process_video.delay(video.pk, video_file.name)

        session = create_session(video=video, host=user)
        return redirect("detail", session.code)

    return HttpResponse("Bad request", status=400)


@login_required
def detail(request, code):

    session = get_object_or_404(StreamSession, code=code)
    if not session.is_active:
        messages.info(request, "Cette séance est terminée.")
        return redirect("render_landing")
    video = session.video
    context = {
        "video": video,
        "session": session,
        "is_host": session.host == request.user,
    }
    return render(request, "rooms/room.html", context)


@login_required
@require_POST
def close_room(request, code):
    session = get_object_or_404(StreamSession, code=code, host=request.user)
    session.is_active = False
    session.ended_at = timezone.now()
    session.save()
    messages.success(request, "La séance est terminée.")
    return redirect("render_landing")
