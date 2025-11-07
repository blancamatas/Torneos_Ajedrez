from django.db import models


class LichessAPIError(Exception):
    """Excepción para errores en la API de Lichess."""

    pass


class Referee(models.Model):

    name = models.CharField(max_length=128, null=True)
    refereeNumber = models.CharField(max_length=32, default=-1, null=True)

    def __str__(self):
        return f"{self.name} ({self.refereeNumber})"
