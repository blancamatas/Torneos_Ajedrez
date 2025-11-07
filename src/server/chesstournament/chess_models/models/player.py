from django.db import models
from .other_models import LichessAPIError
import requests


class Player(models.Model):
    "Model representing a Player"

    name = models.CharField(max_length=256)
    email = models.EmailField(null=True, blank=True)
    country = models.CharField(max_length=2, default="ES")
    lichess_username = models.CharField(
        max_length=150, unique=True, null=True, blank=True
    )

    lichess_rating_bullet = models.IntegerField(default=0)
    lichess_rating_blitz = models.IntegerField(default=0)
    lichess_rating_rapid = models.IntegerField(default=0)
    lichess_rating_classical = models.IntegerField(default=0)

    fide_id = models.IntegerField(unique=True, null=True, blank=True)

    fide_rating_blitz = models.IntegerField(default=0)
    fide_rating_rapid = models.IntegerField(default=0)
    fide_rating_classical = models.IntegerField(default=0)

    creation_date = models.DateField(auto_now_add=True)
    update_date = models.DateField(auto_now=True)

    class Meta:
        unique_together = ("email", "name")

    def __str__(self):
        return self.lichess_username if self.lichess_username else self.name

    def save(self, *args, **kwargs):

        if not self.lichess_username and not self.fide_id:
            self.lichess_username = f"{self.name.lower().replace(' ', '_')}"

        # Variable para verificar si el jugador ya existe en la base de datos
        existing_player = None

        # Caso (a): Si el jugador ya tiene un ID, entonces es una actualización
        if self.id:
            existing_player = Player.objects.filter(id=self.id).first()

        # Caso (b): Verificamos si algún atributo único coincide
        if not existing_player and self.lichess_username:
            existing_player = Player.objects.filter(
                lichess_username=self.lichess_username
            ).first()

        if not existing_player and self.fide_id:
            existing_player = Player.objects.filter(
                fide_id=self.fide_id
            ).first()

        # Caso (c): Verificamos si la pareja (name, email) coincide
        if not existing_player and self.name and self.email:
            existing_player = Player.objects.filter(
                name=self.name, email=self.email
            ).first()

        # Si se encuentra un jugador existente, actualizamos sus campos
        if existing_player:
            self.id = existing_player.id  # Mantenemos el mismo ID
            for field in self._meta.fields:
                if field.name not in ["id", "creation_date"]:
                    setattr(
                        existing_player, field.name, getattr(self, field.name)
                    )
            self = existing_player

            self.get_lichess_user_ratings()

        # Llamamos al método save() original para guardar el jugador
        super().save(*args, **kwargs)

    def check_lichess_user_exists(self):
        """Comprobar si el usuario existe en Lichess."""
        if not self.lichess_username or self.lichess_username.startswith(
            "temp_"
        ):
            return False

        url = f"https://lichess.org/api/user/{self.lichess_username}"
        try:
            response = requests.get(url)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def get_lichess_user_ratings(self):
        """Obtener y actualizar los ratings
        del jugador desde la API de Lichess."""
        if not self.lichess_username or self.lichess_username.startswith(
            "temp_"
        ):
            return

        url = f"https://lichess.org/api/user/{self.lichess_username}"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                self.lichess_rating_bullet = (
                    data.get("perfs", {}).get("bullet", {}).get("rating", 0)
                )
                self.lichess_rating_blitz = (
                    data.get("perfs", {}).get("blitz", {}).get("rating", 0)
                )
                self.lichess_rating_rapid = (
                    data.get("perfs", {}).get("rapid", {}).get("rating", 0)
                )
                self.lichess_rating_classical = (
                    data.get("perfs", {}).get("classical", {}).get("rating", 0)
                )
            else:
                raise LichessAPIError(
                    f"Error al obtener los datos del jugador en Lichess: "
                    f"{response.status_code}"
                )
        except requests.exceptions.RequestException as e:
            raise LichessAPIError(
                f"Error al conectarse a la API de Lichess: {e}"
            )
