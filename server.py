# server.py
# COIT13229 Applied Distributed Systems - Gold Miner Game Server
# This server keeps the official game state.
# Clients send actions using ZMQ REQ/REP.
# The server processes one action at a time to keep the game consistent.

import random
import time
import zmq


HOST = "0.0.0.0"
PORT = 5555

MAP_SIZE = 20
TOTAL_GOLD = 15
GAME_DURATION_SECONDS = 600 


class GameServer:
    def __init__(self):
        self.players = {}
        self.gold_positions = set()
        self.start_time = time.time()
        self.game_over = False
        self.event_log = []

        self.create_gold()

    def create_gold(self):
        """Randomly place gold on the map."""
        while len(self.gold_positions) < TOTAL_GOLD:
            x = random.randint(0, MAP_SIZE - 1)
            y = random.randint(0, MAP_SIZE - 1)
            self.gold_positions.add((x, y))

    def log_event(self, message):
        """Store and print important game events."""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        self.event_log.append(log_message)
        print(log_message)

    def join_player(self, player_id, player_type):
        """Add a new player or return existing player state."""
        if player_id not in self.players:
            position = self.get_empty_position()
            self.players[player_id] = {
                "id": player_id,
                "type": player_type,
                "x": position[0],
                "y": position[1],
                "score": 0,
                "alive": True,
            }
            self.log_event(f"{player_type} player joined: {player_id} at {position}")

        return self.build_response(f"{player_id} joined game")

    def get_empty_position(self):
        """Find a map position that does not currently contain gold or another player."""
        while True:
            x = random.randint(0, MAP_SIZE - 1)
            y = random.randint(0, MAP_SIZE - 1)

            occupied_by_player = any(
                player["x"] == x and player["y"] == y
                for player in self.players.values()
            )

            if (x, y) not in self.gold_positions and not occupied_by_player:
                return x, y

    def move_player(self, player_id, direction):
        """Move a player if the move is valid."""
        if player_id not in self.players:
            return self.build_response("Player not found", success=False)

        if self.check_game_over():
            return self.build_response("Game is already over", success=False)

        player = self.players[player_id]

        new_x = player["x"]
        new_y = player["y"]

        direction = direction.upper()

        if direction == "UP":
            new_y -= 1
        elif direction == "DOWN":
            new_y += 1
        elif direction == "LEFT":
            new_x -= 1
        elif direction == "RIGHT":
            new_x += 1
        else:
            return self.build_response("Invalid direction", success=False)

        if not self.is_inside_map(new_x, new_y):
            return self.build_response("Invalid move: outside map", success=False)

        player["x"] = new_x
        player["y"] = new_y

        self.log_event(f"{player_id} moved {direction} to ({new_x}, {new_y})")

        # Auto collect gold if player moves onto gold
        if (new_x, new_y) in self.gold_positions:
            self.gold_positions.remove((new_x, new_y))
            player["score"] += 1
            self.log_event(f"{player_id} collected gold. Score = {player['score']}")

        return self.build_response(f"{player_id} moved {direction}")

    def is_inside_map(self, x, y):
        return 0 <= x < MAP_SIZE and 0 <= y < MAP_SIZE

    def get_state(self):
        """Return current game state."""
        self.check_game_over()
        return self.build_response("Current game state")

    def check_game_over(self):
        """Check if game should end."""
        time_left = self.get_time_left()

        if len(self.gold_positions) == 0:
            self.game_over = True

        if time_left <= 0:
            self.game_over = True

        return self.game_over

    def get_time_left(self):
        elapsed = time.time() - self.start_time
        return max(0, int(GAME_DURATION_SECONDS - elapsed))

    def get_winner(self):
        if not self.players:
            return None

        winner = max(self.players.values(), key=lambda p: p["score"])
        return {
            "id": winner["id"],
            "score": winner["score"],
        }

    def build_response(self, message, success=True):
        """Build JSON response sent back to client."""
        return {
            "success": success,
            "message": message,
            "map_size": MAP_SIZE,
            "players": list(self.players.values()),
            "gold_positions": list(self.gold_positions),
            "time_left": self.get_time_left(),
            "game_over": self.game_over,
            "winner": self.get_winner() if self.game_over else None,
        }

    def handle_request(self, request):
        """Process one client request at a time."""
        try:
            action = request.get("action", "").upper()
            player_id = request.get("player_id", "")
            player_type = request.get("player_type", "UNKNOWN")

            if action == "JOIN":
                return self.join_player(player_id, player_type)

            if action == "MOVE":
                direction = request.get("direction", "")
                return self.move_player(player_id, direction)

            if action == "GET_STATE":
                return self.get_state()

            if action == "QUIT":
                if player_id in self.players:
                    self.players[player_id]["alive"] = False
                    self.log_event(f"{player_id} quit/disconnected")
                return self.build_response(f"{player_id} quit game")

            return self.build_response("Unknown action", success=False)

        except Exception as e:
            self.log_event(f"Server error: {e}")
            return self.build_response(f"Server error: {e}", success=False)


def main():
    print("Starting Gold Miner Game Server...")
    print(f"Server running on tcp://{HOST}:{PORT}")
    print("Waiting for clients...")

    game = GameServer()

    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind(f"tcp://{HOST}:{PORT}")

    while True:
        request = socket.recv_json()
        response = game.handle_request(request)
        socket.send_json(response)


if __name__ == "__main__":
    main()