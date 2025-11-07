from datetime import date
from rest_framework import status
from rest_framework.response import Response
from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from chess_models.models.other_models import Referee
from chess_models.models import Tournament, Game, Round, Player
from chess_models.models.game import create_rounds
from .serializers import (
    TournamentSerializer,
    GameSerializer,
    RoundSerializer,
    PlayerSerializer,
    RefereeSerializer,
)
from rest_framework import permissions
from rest_framework.pagination import PageNumberPagination
from chess_models.models.constants import Scores
from chess_models.models.tournament import getRanking
from chess_models.models.other_models import LichessAPIError
from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied


class CanUpdateFinishedGame(BasePermission):
    """Permiso personalizado para juegos terminados"""

    def has_object_permission(self, request, view, obj):
        if obj.finished:
            if not request.user.is_authenticated:
                raise PermissionDenied(
                    detail="No tiene permiso para modificar juegos terminados"
                )
            return True
        return True


class CustomPagination(PageNumberPagination):
    """Configuración de paginación personalizada"""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class TournamentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar torneos.
    Permite listar y ver detalles sin autenticación.
    Requiere autenticación para crear, actualizar o eliminar.
    """

    pagination_class = CustomPagination
    queryset = Tournament.objects.all().order_by("-start_date", "-id")
    serializer_class = TournamentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        """
        Establece permisos personalizados:
        - Listado y detalle: Sin autenticación
        - Creación, actualización, eliminación: Requiere autenticación
        """
        if self.action in ["list", "retrieve"]:
            return []
        return super().get_permissions()

    def get_queryset(self):
        """
        Queryset para filtrar torneos
        según parámetros de búsqueda
        """
        queryset = super().get_queryset()

        # Filtramos por nombre
        name = self.request.query_params.get("name")
        if name:
            queryset = queryset.filter(name__icontains=name)

        # Filtramos por tipo de torneo
        tournament_type = self.request.query_params.get("type")
        if tournament_type:
            queryset = queryset.filter(tournament_type=tournament_type)

        return queryset


class GameViewSet(viewsets.ModelViewSet):
    queryset = Game.objects.all()
    serializer_class = GameSerializer

    def get_permissions(self):

        permissions = super().get_permissions()
        if not self.request.user.is_authenticated:
            raise PermissionDenied(
                "Authentication credentials were not provided."
            )
        return permissions

    def create(self, request, *args, **kwargs):

        if not request.user.is_authenticated:
            return Response(
                {"detail": "Authentication credentials were not provided."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        game = self.get_object()
        if set(request.data.keys()) - {"result"}:
            return Response(
                {"detail": "Solo se puede actualizar el campo 'result'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if "result" in request.data and request.data["result"] not in dict(
            Scores.choices
        ):
            return Response(
                {"detail": "Resultado inválido."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if game.finished and not request.user.is_authenticated:
            raise PermissionDenied(
                "No tiene permiso para modificar juegos terminados"
            )

        serializer = self.get_serializer(game, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        if not game.finished:
            serializer.validated_data["finished"] = True

        self.perform_update(serializer)
        return Response(serializer.data)


class RoundViewSet(viewsets.ModelViewSet):
    queryset = Round.objects.all()
    serializer_class = RoundSerializer


class PlayerViewSet(viewsets.ModelViewSet):
    queryset = Player.objects.all()
    serializer_class = PlayerSerializer


class RefereeViewSet(viewsets.ModelViewSet):
    queryset = Referee.objects.all()
    serializer_class = RefereeSerializer


class CreateRoundAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        tournament_id = request.data.get("tournament_id")
        if not tournament_id:
            return Response(
                {"result": False, "message": "Tournament ID is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except Tournament.DoesNotExist:
            return Response(
                {"result": False, "message": "Tournament not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        
        if tournament.getPlayersCount() < 2:
            return Response(
                {
                    "result": False,
                    "message": "Not enough players (minimum 2 required).",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            create_rounds(tournament)
            return Response(
                {"result": True, "message": "Rounds created successfully."},
                status=status.HTTP_201_CREATED,
            )
        except Exception as e:

            return Response(
                {
                    "result": False,
                    "message": f"Error creating rounds: {str(e)}",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )


class SearchTournamentsAPIView(APIView):
    permission_classes = []

    def post(self, request):
        search_string = request.data.get("search_string", "").strip()

        if not search_string:
            return Response(
                {"results": False, "message": "search_string is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        tournaments = Tournament.objects.filter(
            name__icontains=search_string
        ).order_by("-name")

        serializer = TournamentSerializer(tournaments, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)



    
class TournamentCreateAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data.copy()

        serializer = TournamentSerializer(
            data=data, context={"request": request}
        )
        if serializer.is_valid():
            tournament = serializer.save()
            return Response(
                TournamentSerializer(tournament).data,
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    



class GetRanking(APIView):
    permission_classes = []

    def get(self, request, tournament_id):
        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except Tournament.DoesNotExist:
            return Response(
                {
                    "result": False,
                    "message":
                    f"Error:Tournament with ID {tournament_id} not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        ranking_data = getRanking(tournament)

        return Response(ranking_data, status=status.HTTP_200_OK)


class GetPlayers(APIView):

    def get(self, request, tournament_id):

        # Intentamos obtener el torneo
        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except Tournament.DoesNotExist:
            return Response(
                {
                    "result": False,
                    "message":
                    f"Error: Tournament with ID {tournament_id} not found.",
                },
                status=404,
            )

        # Obtenemos la lista de jugadores del torneo
        players = Player.objects.filter(tournament=tournament)

        # Organizamos la información de los jugadores
        player_data = []
        for player in players:
            # Extraemos la información del jugador
            player_info = {
                "id": player.id,
                "lichess_username": (
                    player.lichess_username
                    if player.lichess_username
                    else player.name
                ),
            }

            player_data.append(player_info)

        return Response(player_data)


class GetRoundResults(APIView):
    permission_classes = []

    def get(self, request, tournament_id):
        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except Tournament.DoesNotExist:
            return Response(
                {"result": False, "message": "Tournament not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        rounds = Round.objects.filter(tournament=tournament).order_by("id")
        games = Game.objects.filter(round__tournament=tournament).order_by(
            "rankingOrder"
        )

        results = []
        for round_obj in rounds:
            round_data = {
                "round_id": round_obj.id,
                "round_name": round_obj.name,
                "start_date": round_obj.start_date,
                "games": [],
            }

            round_games = games.filter(round=round_obj)
            for game in round_games:
                game_data = {
                    "game_id": game.id,
                    "rankingOrder": game.rankingOrder,
                    "white": {
                        "id": game.white.id,
                        "name": (
                            game.white.lichess_username
                            if game.white.lichess_username
                            else game.white.name
                        ),
                    },
                    "black": {
                        "id": game.black.id if game.black else None,
                        "name": (
                            game.black.lichess_username
                            if game.black and game.black.lichess_username
                            else (game.black.name if game.black else None)
                        ),
                    },
                    "result": game.result,
                    "finished": game.finished,
                }
                round_data["games"].append(game_data)

            results.append(round_data)

        return Response(
            {"result": True, "rounds": results}, status=status.HTTP_200_OK
        )


class UpdateLichessGameAPIView(APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        game_id = request.data.get("game_id")
        lichess_game_id = request.data.get("lichess_game_id")
        username = request.data.get("lichess_username")

        if not game_id or not lichess_game_id:
            return Response(
                {
                    "result": False,
                    "message": "Se requieren game_id y lichess_game_id",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            game = Game.objects.get(id=game_id)
        except Game.DoesNotExist:
            return Response(
                {"result": False, "message": "Partida no existe"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if game.finished:
            return Response(
                {"result": False, "message": "Partida ya terminada"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result, white_username, black_username = (
                game.get_lichess_game_result(lichess_game_id)
            )

            game.result = result
            game.finished = True
            game.save()

            return Response(
                {
                    "result": True,
                    "message": "Partida actualizada correctamente",
                },
                status=status.HTTP_200_OK,
            )

        except LichessAPIError as e:
            error_msg = str(e)
            if "404" in error_msg:
                error_msg = "Failed to fetch data for game"
            elif "no coinciden" in error_msg:
                error_msg = f"Players for game {lichess_game_id} are different"

            return Response(
                {"result": False, "message": error_msg},
                status=status.HTTP_400_BAD_REQUEST,
            )


class UpdateOTBGameAPIView(APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        game_id = request.data.get("game_id")
        otb_result = request.data.get("otb_result")
        email = request.data.get("email")

        if otb_result == "White wins (1-0)":
            otb_result = Scores.WHITE

        if otb_result not in [Scores.WHITE, Scores.BLACK, Scores.DRAW]:
            return Response(
                {"result": False, "message": "Invalid game result."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            game = Game.objects.get(id=game_id)
        except Game.DoesNotExist:
            return Response(
                {"result": False, "message": "Game does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if game.finished:
            return Response(
                {
                    "result": False,
                    "message":
                    "Game is blocked, only administrator can update it.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if email not in [game.white.email, game.black.email]:
            return Response(
                {
                    "result": False,
                    "message": "Email does not match any player in this game.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # Actualizamos el resultado y marcamos como finalizado
        game.result = otb_result
        game.finished = True
        game.save()

        return Response(
            {"result": True, "message": "Game updated by player."},
            status=status.HTTP_200_OK,
        )


class AdminUpdateGameAPIView(APIView):
    def post(self, request):
        game_id = request.data.get("game_id")
        otb_result = request.data.get("otb_result")

        if otb_result not in [Scores.WHITE, Scores.BLACK, Scores.DRAW]:
            return Response(
                {"result": False, "message": "Invalid game result."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            game = Game.objects.get(id=game_id)
        except Game.DoesNotExist:
            return Response(
                {"result": False, "message": "Game does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Verificamos si el usuario es el administrador del torneo
        tournament = game.round.tournament
        if tournament.administrativeUser != request.user:
            return Response(
                {
                    "result": False,
                    "message": "Only the user that create the tournament can update it"
                },
                status=status.HTTP_403_FORBIDDEN
            )


        # Actualizamos el resultado y marcar el juego como finalizado
        game.result = otb_result
        game.finished = True
        game.save()

        return Response(
            {"result": True, "message": "Game updated by administrator"},
            status=status.HTTP_200_OK,
        )
