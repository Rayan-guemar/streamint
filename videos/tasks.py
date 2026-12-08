from celery import shared_task

from videos.models import Video
from videos.services import process_video_with_ffmpeg


@shared_task
def task_process_video(video_id: int):
    video = Video.objects.filter(pk=video_id).first()
    if video:
        process_video_with_ffmpeg(video)
