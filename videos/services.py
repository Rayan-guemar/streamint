import os
import subprocess

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files import File

from videos.models import Video


def get_hls_dir() -> str:
    return os.path.join(settings.MEDIA_ROOT, "hls")


def get_hls_path(name: str) -> str:
    return os.path.join(get_hls_dir(), name)


def get_original_dir() -> str:
    return os.path.join(settings.MEDIA_ROOT, "originals")


def get_original_path(name: str) -> str:
    return os.path.join(get_original_dir(), name)


def get_clean_name(name: str) -> str:
    base_name, _ = os.path.splitext(name)
    return base_name.replace(" ", "_")


def ensure_directory_exists(dir_path: str) -> None:
    os.makedirs(dir_path, exist_ok=True)


def write_file_chunks(file_path: str, file: File) -> None:
    with open(file_path, "wb") as f:
        for chunk in file.chunks():
            f.write(chunk)


def execute_ffmpeg_command(command: list) -> None:
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    stderr_output = []
    for line in process.stderr:
        print(line, end="")
        stderr_output.append(line)

    process.wait()

    if process.returncode != 0:
        raise subprocess.CalledProcessError(
            process.returncode, command, stderr="".join(stderr_output)
        )


def save_uploaded_video(file: File, owner: User) -> Video:
    video = Video.objects.create(owner=owner, title=get_clean_name(file.name))
    file_name = f"{video.pk}_{file.name}"
    ensure_directory_exists(get_original_dir())
    write_file_chunks(get_original_path(file_name), file)
    video.file = f"originals/{file_name}"
    video.save()
    return video


def build_ffmpeg_command(original_file_path: str, video_hls_dir: str) -> list:
    audio_probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=index",
            "-of",
            "csv=p=0",
            original_file_path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    audio_input = []
    audio_stream = "0:a:0"

    if not audio_probe.stdout.strip():
        audio_input = [
            "-f",
            "lavfi",
            "-i",
            "anullsrc=channel_layout=stereo:sample_rate=44100",
        ]
        audio_stream = "1:a:0"

    command = [
        "ffmpeg",
        "-nostdin",
        "-y",
        "-i",
        original_file_path,
        *audio_input,
        "-filter_complex",
        "[0:v]fps=30,scale=1280:720:force_original_aspect_ratio=decrease:"
        "force_divisible_by=2,pad=1280:720:(ow-iw)/2:(oh-ih)/2[v1];"
        "[0:v]fps=30,scale=854:480:force_original_aspect_ratio=decrease:"
        "force_divisible_by=2,pad=854:480:(ow-iw)/2:(oh-ih)/2[v2];"
        "[0:v]fps=30,scale=640:360:force_original_aspect_ratio=decrease:"
        "force_divisible_by=2,pad=640:360:(ow-iw)/2:(oh-ih)/2[v3]",
        "-map",
        "[v1]",
        "-map",
        "[v2]",
        "-map",
        "[v3]",
        "-map",
        audio_stream,
        "-map",
        audio_stream,
        "-map",
        audio_stream,
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-g",
        "60",
        "-keyint_min",
        "60",
        "-sc_threshold",
        "0",
        "-b:v:0",
        "2M",
        "-maxrate:v:0",
        "2.1M",
        "-bufsize:v:0",
        "3M",
        "-b:v:1",
        "800k",
        "-maxrate:v:1",
        "850k",
        "-bufsize:v:1",
        "1.2M",
        "-b:v:2",
        "500k",
        "-maxrate:v:2",
        "550k",
        "-bufsize:v:2",
        "750k",
        "-c:a",
        "aac",
        "-b:a:0",
        "128k",
        "-b:a:1",
        "128k",
        "-b:a:2",
        "96k",
        "-shortest",
        "-f",
        "hls",
        "-hls_time",
        "4",
        "-hls_playlist_type",
        "vod",
        "-hls_flags",
        "independent_segments",
        "-hls_segment_type",
        "mpegts",
        "-hls_segment_filename",
        os.path.join(video_hls_dir, "stream_%v_%d.ts"),
        "-master_pl_name",
        "master.m3u8",
        "-var_stream_map",
        "v:0,a:0 v:1,a:1 v:2,a:2",
        os.path.join(video_hls_dir, "stream_%v.m3u8"),
    ]

    return command


def process_video_with_ffmpeg(video: Video) -> None:
    video.status = Video.Status.PROCESSING
    video.save()

    video_hls_dir = get_hls_path(str(video.pk))
    ensure_directory_exists(video_hls_dir)

    try:
        command = build_ffmpeg_command(video.file.path, video_hls_dir)
        execute_ffmpeg_command(command)
        video.status = Video.Status.READY
    except subprocess.CalledProcessError:
        video.status = Video.Status.ERROR

    video.save()
