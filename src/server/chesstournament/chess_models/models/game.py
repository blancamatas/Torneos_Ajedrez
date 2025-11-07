from django.db import IntegrityError, models
from .player import Player
from .round import Round
from .constants import Scores
import requests
from django.db import transaction
from .tournament import Tournament
from .constants import TournamentType
from .other_models import LichessAPIError


class Game(models.Model):

    tournament = models.ForeignKey(
        Tournament, on_delete=models.CASCADE, related_name="games", null=True
    )
    white = models.ForeignKey(
        Player,
        null=True,
        on_delete=models.CASCADE,
        related_name="game_as_whites",
    )
    black = models.ForeignKey(
        Player,
        null=True,
        on_delete=models.CASCADE,
        related_name="game_as_blacks",
    )
    finished = models.BooleanField(default=False)
    round = models.ForeignKey(Round, null=False, on_delete=models.CASCADE)
    start_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)
    result = models.CharField(
        max_length=1, default=Scores.NOAVAILABLE, choices=Scores.choices
    )
    rankingOrder = models.IntegerField(default=0, null=True)

    def __str__(self):
        whites = (
            f"{self.white.lichess_username}({self.white.id})"
            if self.white
            else "None"
        )
        blacks = (
            f"{self.black.lichess_username}({self.black.id})"
            if self.black
            else "None"
        )
        result = self.get_result_display()
        return f"{whites} vs {blacks} = {result}"

    def get_lichess_game_result(self, game_id):
        """
        Obtiene resultado de Lichess y verifica jugadores
        Devuelve: (resultado, username_blanco, username_negro)
        Lanza LichessAPIError cuando:
        - No se puede conectar a Lichess
        - Los datos del juego son inválidos
        - Los jugadores no coinciden
        (solo si ambos están definidos en el juego local)
        """
        
        url = f"https://lichess.org/api/game/{game_id}"
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()

            try:
                white = data["players"]["white"]["user"]["id"]
                black = data["players"]["black"]["user"]["id"]
            except KeyError:
                white = data["players"]["white"]["userId"]
                black = data["players"]["black"]["userId"]

            if hasattr(self, "white") and hasattr(self, "black"):
                if (
                    self.white
                    and self.black
                    and (
                        self.white.lichess_username.lower() != white.lower()
                        or self.black.lichess_username.lower() != black.lower()
                    )
                ):
                    raise LichessAPIError(
                        "Los jugadores de la partida no coinciden"
                    )

            winner = data.get("winner")

            # Mapeamos resultado
            if winner == "white":
                result = Scores.WHITE
            elif winner == "black":
                result = Scores.BLACK
            else:
                result = Scores.DRAW

            return result, white, black

        except requests.exceptions.Timeout:
            raise LichessAPIError("Timeout al conectar con Lichess API")
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                raise LichessAPIError("404 Partida no encontrada en Lichess")
            raise LichessAPIError(
                f"Error HTTP {e.response.status_code} al "
                "conectar con Lichess API"
            )
        except requests.exceptions.RequestException as e:
            raise LichessAPIError(f"Error al conectar con Lichess API: {e}")
        except KeyError as e:
            raise LichessAPIError(
                f"Datos inválidos de Lichess: Falta clave {str(e)}"
            )
        except ValueError as e:
            raise LichessAPIError(f"Datos inválidos de Lichess: {str(e)}")


def create_rounds(tournament, swissByes=[]):
    """
    Implementación que maneja todos los tipos de torneos round-robin
    """
    if tournament.tournament_type not in [
        TournamentType.ROUNDROBIN,
        TournamentType.DOUBLEROUNDROBIN,
        TournamentType.SWISS,
        TournamentType.DOUBLEROUNDROBINSAMEDAY,
    ]:
        raise ValueError(
            f"Tipo de torneo {tournament.tournament_type} no soportado"
        )

    players = list(tournament.players.all())
    num_players = len(players)

    if num_players % 2 != 0 and not any(
        p.lichess_username == "BYE" for p in players
    ):
        try:
            bye_player = Player.objects.create(
                lichess_username="BYE", name="BYE"
            )
            tournament.players.add(bye_player)
            players.append(bye_player)
            num_players += 1
        except IntegrityError:
            bye_player = Player.objects.get(lichess_username="BYE")
            tournament.players.add(bye_player)
            players.append(bye_player)
            num_players += 1

    if tournament.tournament_type == TournamentType.ROUNDROBIN:
        num_rounds = num_players - 1
        rounds_to_generate = 1
    elif tournament.tournament_type == TournamentType.DOUBLEROUNDROBIN:
        num_rounds = (num_players - 1) * 2
        rounds_to_generate = 1
    elif tournament.tournament_type == TournamentType.DOUBLEROUNDROBINSAMEDAY:
        num_rounds = (num_players - 1) * 2
        rounds_to_generate = 2

    half = num_players // 2

    with transaction.atomic():
        round_counter = 1
        for round_num in range(num_rounds // rounds_to_generate):
            for reverse in [False, True][:rounds_to_generate]:
                round = Round.objects.create(
                    name=f"round_{round_counter:03}",
                    tournament=tournament,
                    round_number=round_counter,
                )
                round_counter += 1

                for i in range(half):
                    if (
                        tournament.tournament_type
                        == TournamentType.DOUBLEROUNDROBINSAMEDAY
                    ):
                        white_num, black_num = get_berger_pairing(
                            round_num, i, num_players
                        )
                        if reverse:
                            white_num, black_num = black_num, white_num
                    else:
                        white_num, black_num = get_berger_pairing(
                            round_num, i, num_players
                        )
                        if (
                            reverse
                            and tournament.tournament_type
                            == TournamentType.DOUBLEROUNDROBIN
                        ):
                            white_num, black_num = black_num, white_num

                    white = players[white_num - 1]
                    black = players[black_num - 1]

                    if "BYE" in [
                        white.lichess_username,
                        black.lichess_username,
                    ]:
                        result = Scores.BYE_U
                        if white.lichess_username == "BYE":
                            white, black = black, white
                    else:
                        result = Scores.NOAVAILABLE
                

                    Game.objects.create(
                        white=white,
                        black=black,
                        round=round,
                        result=result,
                        tournament=tournament,
                        rankingOrder=i + 1,
                    )
                    


def get_berger_pairing(round_num, table_pos, num_players):
    """
    Tablas de Berger ajustadas para diferentes números de jugadores
    """
    if num_players == 5 or num_players == 6:
        berger_table = [
            [(1, 6), (2, 5), (3, 4)],
            [(6, 4), (5, 3), (1, 2)],
            [(2, 6), (3, 1), (4, 5)],
            [(6, 5), (1, 4), (2, 3)],
            [(3, 6), (4, 2), (5, 1)],
        ]
    elif num_players == 7 or num_players == 8:
        berger_table = [
            [(1, 8), (2, 7), (3, 6), (4, 5)],
            [(8, 5), (6, 4), (7, 3), (1, 2)],
            [(2, 8), (3, 1), (4, 7), (5, 6)],
            [(8, 6), (7, 5), (1, 4), (2, 3)],
            [(3, 8), (4, 2), (5, 1), (6, 7)],
            [(4, 8), (5, 3), (6, 2), (7, 1)],
            [(8, 7), (1, 6), (2, 5), (3, 4)],
            [(8, 1), (7, 2), (6, 3), (5, 4)],
            [(5, 8), (4, 6), (3, 7), (2, 1)],
            [(8, 2), (1, 3), (7, 4), (6, 5)],
            [(6, 8), (5, 7), (4, 1), (3, 2)],
            [(8, 3), (2, 4), (1, 5), (7, 6)],
            [(8, 4), (3, 5), (2, 6), (1, 7)],
            [(7, 8), (6, 1), (5, 2), (4, 3)],
        ]
    elif num_players == 10:
        berger_table = [
            [(1,10), (2,9), (3,8), (4,7), (5,6)],
            [(10,6), (7,5), (8,4), (9,3), (1,2)],
            [(2,10), (3,1), (4,9), (5,8), (6,7)],
            [(10,7), (8,6), (9,5), (1,4), (2,3)],
            [(3,10), (4,2), (5,1), (6,9), (7,8)],
            [(10,8), (9,7), (1,6), (2,5), (3,4)],
            [(4,10), (5,3), (6,2), (7,1), (8,9)],
            [(10,9), (1,8), (2,7), (3,6), (4,5)],
            [(5,10), (6,4), (7,3), (8,2), (9,1)],
        ]
        return berger_table[round_num][table_pos]
    else:
        n = num_players
        if round_num == 0:
            if table_pos == 0:
                return (1, n)
            else:
                return (1 + table_pos, n - table_pos)
        else:
            rotated = [1] + [
                ((n - 1 + round_num - i) % (n - 1)) + 2 for i in range(n - 1)
            ]
            if table_pos == 0:
                return (rotated[0], rotated[-1])
            else:
                return (rotated[table_pos], rotated[-1 - table_pos])

    return berger_table[round_num % len(berger_table)][table_pos]
