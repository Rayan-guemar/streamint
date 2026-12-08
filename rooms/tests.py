import pytest
from django.contrib.auth.models import User

from rooms.models import StreamSession
from videos.models import Video


@pytest.fixture
def hote(db):
    return User.objects.create_user(username="hote", password="motdepasse123")


@pytest.fixture
def invite(db):
    return User.objects.create_user(username="invite", password="motdepasse123")


@pytest.fixture
def video(hote):
    return Video.objects.create(
        owner=hote, title="film", file="videos/film.mp4", status=Video.Status.READY
    )


@pytest.fixture
def seance(hote, video):
    return StreamSession.objects.create(host=hote, video=video, code="ABCD1234", link="/abcd")


def test_accueil_demande_connexion(client, db):
    reponse = client.get("/")
    assert reponse.status_code == 302
    assert "/accounts/login/" in reponse.url


def test_accueil_affiche_mes_videos(client, hote, video):
    client.force_login(hote)
    reponse = client.get("/")
    assert reponse.status_code == 200
    assert "film" in reponse.content.decode()


def test_creer_une_seance(client, hote, video):
    client.force_login(hote)
    reponse = client.post("/rooms/create", {"pk_video": video.pk})
    seance = StreamSession.objects.get()
    assert seance.host == hote
    assert seance.video == video
    assert reponse.url == f"/rooms/{seance.code}"


def test_rejoindre_avec_le_code(client, invite, seance):
    client.force_login(invite)
    reponse = client.get(f"/rooms/{seance.code}")
    assert reponse.status_code == 200
    assert seance.code in reponse.content.decode()
    assert "Terminer la séance" not in reponse.content.decode()


def test_hote_voit_le_bouton_terminer(client, hote, seance):
    client.force_login(hote)
    reponse = client.get(f"/rooms/{seance.code}")
    assert "Terminer la séance" in reponse.content.decode()


def test_code_inconnu(client, invite):
    client.force_login(invite)
    reponse = client.get("/rooms/INCONNU")
    assert reponse.status_code == 404


def test_message_pendant_la_conversion(client, hote, seance, video):
    video.status = Video.Status.PROCESSING
    video.save()
    client.force_login(hote)
    reponse = client.get(f"/rooms/{seance.code}")
    assert "en cours de conversion" in reponse.content.decode()


def test_hote_termine_la_seance(client, hote, seance):
    client.force_login(hote)
    reponse = client.post(f"/rooms/{seance.code}/close")
    seance.refresh_from_db()
    assert reponse.url == "/"
    assert seance.is_active is False
    assert seance.ended_at is not None


def test_invite_ne_peut_pas_terminer(client, invite, seance):
    client.force_login(invite)
    reponse = client.post(f"/rooms/{seance.code}/close")
    seance.refresh_from_db()
    assert reponse.status_code == 404
    assert seance.is_active is True


def test_seance_terminee_renvoie_a_l_accueil(client, invite, seance):
    seance.is_active = False
    seance.save()
    client.force_login(invite)
    reponse = client.get(f"/rooms/{seance.code}", follow=True)
    assert "Cette séance est terminée." in reponse.content.decode()


def test_pas_la_video_d_un_autre(client, invite, video):
    client.force_login(invite)
    reponse = client.post("/rooms/create", {"pk_video": video.pk})
    assert reponse.status_code == 404
    assert StreamSession.objects.count() == 0


def test_salle_sans_requetes_en_trop(client, invite, seance, django_assert_max_num_queries):
    client.force_login(invite)
    with django_assert_max_num_queries(4):
        client.get(f"/rooms/{seance.code}")
