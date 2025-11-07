from django.urls import path, include
from django.contrib import admin
from rest_framework.routers import DefaultRouter
from api.views import (
    RefereeViewSet,
    PlayerViewSet,
    GameViewSet,
    TournamentViewSet,
    RoundViewSet,
    CreateRoundAPIView,
    SearchTournamentsAPIView,
    TournamentCreateAPIView,
    GetRanking,
    GetPlayers,
    GetRoundResults,
    UpdateLichessGameAPIView,
    UpdateOTBGameAPIView,
    AdminUpdateGameAPIView,
)

from chess_models.views import CustomUserViewSet

router = DefaultRouter()
router.register(r"referees", RefereeViewSet)
router.register(r"players", PlayerViewSet)
router.register(r"games", GameViewSet)
router.register(r"tournaments", TournamentViewSet)
router.register(r"rounds", RoundViewSet)
router.register(r"users", CustomUserViewSet, basename="user")

urlpatterns = [
    path("api/v1/", include(router.urls)),
    path("api/v1/", include("djoser.urls.authtoken")),
    # Si queremos usar el path con /auth
    # path("api/v1/auth/", include("djoser.urls")),
    # path("api/v1/auth/", include("djoser.urls.authtoken")),
    path("api/v1/admin/", admin.site.urls),
    path(
        "api/v1/create_round/",
        CreateRoundAPIView.as_view(),
        name="create-round",
    ),
    path(
        "api/v1/searchTournaments/",
        SearchTournamentsAPIView.as_view(),
        name="search-tournaments",
    ),
    path(
        "api/v1/tournament_create/",
        TournamentCreateAPIView.as_view(),
        name="tournament-create",
    ),
    path(
        "api/v1/get_ranking/<int:tournament_id>/",
        GetRanking.as_view(),
        name="get-ranking",
    ),
    path(
        "api/v1/get_players/<int:tournament_id>/",
        GetPlayers.as_view(),
        name="get-players",
    ),
    path(
        "api/v1/get_round_results/<int:tournament_id>/",
        GetRoundResults.as_view(),
        name="get-round-results",
    ),
    path(
        "api/v1/update_lichess_game/",
        UpdateLichessGameAPIView.as_view(),
        name="update-lichess-game",
    ),
    path(
        "api/v1/update_otb_game/",
        UpdateOTBGameAPIView.as_view(),
        name="update-otb-game",
    ),
    path(
        "api/v1/admin_update_game/",
        AdminUpdateGameAPIView.as_view(),
        name="admin-update-game",
    ),
]
