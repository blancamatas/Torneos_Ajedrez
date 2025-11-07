from django.contrib import admin
from chess_models.models.tournament import Tournament, RankingSystemClass
from chess_models.models.game import Game
from chess_models.models.player import Player
from chess_models.models.other_models import Referee
from chess_models.models.round import Round
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User


class TournamentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "administrativeUser",
        "start_date",
        "end_date",
        "tournament_type",
        "board_type",
    )
    list_filter = ("tournament_type", "board_type", "start_date")
    search_fields = ("name", "administrativeUser__username")
    filter_horizontal = ("players", "rankingList")
    raw_id_fields = ("administrativeUser", "referee")

    fieldsets = (
        (
            "Información Básica",
            {
                "fields": (
                    "name",
                    "administrativeUser",
                    "referee",
                    "start_date",
                    "end_date",
                )
            },
        ),
        (
            "Configuración del Torneo",
            {
                "fields": (
                    "tournament_type",
                    "tournament_speed",
                    "board_type",
                    "timeControl",
                    "max_update_time",
                )
            },
        ),
        (
            "Sistema de Puntos",
            {"fields": ("win_points", "draw_points", "lose_points")},
        ),
        ("Participantes", {"fields": ("players",)}),
        (
            "Opciones Avanzadas",
            {"fields": ("only_administrative", "number_of_rounds_for_swiss")},
        ),
    )


class GameAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "round",
        "white",
        "black",
        "result",
        "finished",
        "tournament",
    )
    list_filter = ("finished", "round__tournament")
    search_fields = ("white__name", "black__name", "round__tournament__name")
    raw_id_fields = ("white", "black", "round")

    def tournament(self, obj):
        return obj.round.tournament if obj.round else None

    tournament.short_description = "Torneo"


class RoundAdmin(admin.ModelAdmin):
    list_display = ("tournament", "round_number", "start_date", "end_date")
    list_filter = ("tournament",)
    search_fields = ("tournament__name",)


class PlayerAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "fide_id",
        "lichess_username",
        "fide_rating_classical",
        "lichess_rating_classical",
    )
    search_fields = ("name", "fide_id", "lichess_username")


class RefereeAdmin(admin.ModelAdmin):
    list_display = ("name", "refereeNumber")
    search_fields = ("name", "refereeNumber")


class CustomUserAdmin(UserAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "is_active",
    )
    list_filter = ("is_staff", "is_superuser", "is_active")
    search_fields = ("username", "first_name", "last_name", "email")


admin.site.register(Tournament, TournamentAdmin)
admin.site.register(Game, GameAdmin)
admin.site.register(Round, RoundAdmin)
admin.site.register(Player, PlayerAdmin)
admin.site.register(Referee, RefereeAdmin)
admin.site.register(RankingSystemClass)

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
