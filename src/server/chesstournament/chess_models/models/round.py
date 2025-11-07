from django.db import models
from .tournament import Tournament


class Round(models.Model):
    tournament = models.ForeignKey(
        Tournament, on_delete=models.CASCADE, related_name="rounds"
    )
    name = models.CharField(max_length=128, blank=False)
    round_number = models.IntegerField(default=0)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    finish = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name}"
