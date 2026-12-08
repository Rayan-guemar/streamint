import pytest
from django.contrib.auth.models import User


@pytest.fixture
def admin_client_connecte(client, db):
    client.login(username="admin", password="projetinfo1A")
    return client


def test_compte_admin_par_defaut(db):
    admin = User.objects.get(username="admin")
    assert admin.is_superuser
    assert admin.check_password("projetinfo1A")


@pytest.mark.parametrize(
    "adresse",
    [
        "/admin/",
        "/admin/auth/user/",
        "/admin/videos/video/",
        "/admin/rooms/streamsession/",
        "/admin/rooms/streamparticipant/",
    ],
)
def test_pages_admin(admin_client_connecte, adresse):
    reponse = admin_client_connecte.get(adresse)
    assert reponse.status_code == 200


def test_inscription(client, db):
    reponse = client.post(
        "/accounts/register/",
        {"username": "nouveau", "password1": "UnMotDePasse123", "password2": "UnMotDePasse123"},
    )
    assert reponse.status_code == 302
    assert User.objects.filter(username="nouveau").exists()
