from django.contrib.auth.hashers import make_password
from django.db import migrations


def creer_admin(apps, schema_editor):
    User = apps.get_model("auth", "User")
    if not User.objects.filter(username="admin").exists():
        User.objects.create(
            username="admin",
            password=make_password("projetinfo1A"),
            is_staff=True,
            is_superuser=True,
        )


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0002_delete_user"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(creer_admin, migrations.RunPython.noop),
    ]
