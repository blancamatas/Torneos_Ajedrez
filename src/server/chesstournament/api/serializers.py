from django.db import IntegrityError
from rest_framework import serializers
from chess_models.models import Tournament, Game, Round, Player, Referee
from django.contrib.auth.models import User
from datetime import date


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]


class PlayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Player
        fields = "__all__"
        read_only_fields = ["creation_date", "update_date"]


class RefereeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Referee
        fields = "__all__"




class TournamentSerializer(serializers.ModelSerializer):
    rankingList = serializers.ListField(
        child=serializers.CharField(max_length=2),
        write_only=True,
        required=False
    )
    players = serializers.CharField(write_only=True, required=False)
    rankingList_display = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Tournament
        fields = [
            "id", "name", "tournament_type", "tournament_speed", "board_type",
            "start_date", "end_date", "max_update_time", "only_administrative",
            "win_points", "draw_points", "lose_points", "timeControl",
            "number_of_rounds_for_swiss", "administrativeUser", "referee",
            "rankingList", "rankingList_display", "players"
        ]
        extra_kwargs = {
            "start_date": {"required": False},
            "administrativeUser": {"read_only": True},
        }

    def get_rankingList_display(self, obj):
        return [r.value for r in obj.getRankingList()]

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep["rankingList"] = rep.pop("rankingList_display", [])
        return rep


    def create(self, validated_data):
        players_data = validated_data.pop("players", "")
        ranking_list = validated_data.pop('rankingList', [])

        tournament = Tournament.objects.create(
            **validated_data,
            administrativeUser=self.context["request"].user,
            start_date=validated_data.get("start_date") or date.today()
        )

        for method in ranking_list:
            tournament.addToRankingList(method)

        if players_data:
            lines = players_data.strip().splitlines()
            header = lines[0].strip().lower()
            player_lines = lines[1:]

            if header == "lichess_username":
                for username in player_lines:
                    username = username.strip()
                    if username:
                        if not Player(lichess_username=username).check_lichess_user_exists():
                            raise serializers.ValidationError(
                                {"detail": f"can not add players to tournament"}
                            )

                        player, _ = Player.objects.get_or_create(
                            lichess_username=username,
                            defaults={"name": username}
                        )
                        tournament.players.add(player)

            elif header == "name, email":
                for line in player_lines:
                    try:
                        name, email = [v.strip() for v in line.split(",")]
                        player, _ = Player.objects.get_or_create(
                            email=email,
                            defaults={"name": name}
                        )
                        tournament.players.add(player)
                    except ValueError:
                        print(f"Línea inválida OTB: {line}")

        return tournament



    
class RoundSerializer(serializers.ModelSerializer):
    tournament = TournamentSerializer(read_only=True)

    class Meta:
        model = Round
        fields = "__all__"
        read_only_fields = ["start_date", "end_date"]


class GameSerializer(serializers.ModelSerializer):
    tournament = TournamentSerializer(read_only=True)
    white = serializers.PrimaryKeyRelatedField(queryset=Player.objects.all())
    black = serializers.PrimaryKeyRelatedField(queryset=Player.objects.all())
    round = serializers.PrimaryKeyRelatedField(queryset=Round.objects.all())

    class Meta:
        model = Game
        fields = "__all__"
        read_only_fields = ["start_date", "update_date", "finished"]
        extra_kwargs = {"round": {"required": True}}
