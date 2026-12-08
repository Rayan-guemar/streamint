import subprocess

import pytest
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from videos import services
from videos.models import Video


@pytest.fixture
def proprietaire(db):
    return User.objects.create_user(username="proprio", password="motdepasse123")


@pytest.fixture
def video(proprietaire, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    fichier = SimpleUploadedFile("mon film.mp4", b"contenu")
    return services.save_uploaded_video(fichier, proprietaire)


def test_upload_enregistre_le_fichier(video, tmp_path):
    assert video.title == "mon_film"
    assert video.status == Video.Status.UPLOADED
    assert (tmp_path / "originals" / f"{video.pk}_mon film.mp4").exists()


def test_commande_ffmpeg_trois_qualites(monkeypatch):
    sonde = subprocess.CompletedProcess([], 0, stdout="1\n")
    monkeypatch.setattr(services.subprocess, "run", lambda *args, **kwargs: sonde)
    commande = services.build_ffmpeg_command("film.mp4", "dossier")
    texte = " ".join(commande)
    assert "1280:720" in texte
    assert "854:480" in texte
    assert "640:360" in texte
    assert "anullsrc" not in texte


def test_conversion_reussie(video, monkeypatch):
    monkeypatch.setattr(services, "build_ffmpeg_command", lambda original, dossier: [])
    monkeypatch.setattr(services, "execute_ffmpeg_command", lambda commande: None)
    services.process_video_with_ffmpeg(video)
    video.refresh_from_db()
    assert video.status == Video.Status.READY


def test_conversion_ratee(video, monkeypatch):
    def echec(commande):
        raise subprocess.CalledProcessError(1, commande)

    monkeypatch.setattr(services, "build_ffmpeg_command", lambda original, dossier: [])
    monkeypatch.setattr(services, "execute_ffmpeg_command", echec)
    services.process_video_with_ffmpeg(video)
    video.refresh_from_db()
    assert video.status == Video.Status.ERROR
