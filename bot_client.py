# bot_client.py
# COIT13229 Applied Distributed Systems - Bot Client
# This bot connects to the Gold Miner server using ZMQ REQ/REP.
# It automatically moves toward the nearest gold.

import random
import sys
import time
import zmq

SERVER_ADDRESS = "tcp://127.0.0.1:5555"

# You can run multiple bots by giving different IDs:
# python bot_client.py bot1
# python bot_client.py bot2
BOT_ID = sys.argv[1] if len(sys.argv) > 1 else "bot1"


def send_request(socket, request):
    """Send one request and wait for server reply."""
    socket.send_json(request)
    return socket.recv_json()


def find_my_player(state):
    """Find this bot's player object from the server state."""
    for player in state["players"]:
        if player["id"] == BOT_ID:
            return player
    return None


def choose_direction_towards_gold(bot, gold_positions):
    """Choose a simple move direction toward the nearest gold."""
    if not gold_positions:
        return random.choice(["UP", "DOWN", "LEFT", "RIGHT"])

    bot_x = bot["x"]
    bot_y = bot["y"]

    # Find nearest gold using Manhattan distance
    nearest_gold = min(
        gold_positions,
        key=lambda pos: abs(pos[0] - bot_x) + abs(pos[1] - bot_y),
    )

    gold_x, gold_y = nearest_gold

    # Move horizontally or vertically toward nearest gold
    possible_directions = []

    if gold_x > bot_x:
        possible_directions.append("RIGHT")
    elif gold_x < bot_x:
        possible_directions.append("LEFT")

    if gold_y > bot_y:
        possible_directions.append("DOWN")
    elif gold_y < bot_y:
        possible_directions.append("UP")

    if possible_directions:
        return random.choice(possible_directions)

    return random.choice(["UP", "DOWN", "LEFT", "RIGHT"])


def main():
    print(f"Starting bot client: {BOT_ID}")
    print(f"Connecting to server: {SERVER_ADDRESS}")

    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect(SERVER_ADDRESS)

    join_request = {
        "action": "JOIN",
        "player_id": BOT_ID,
        "player_type": "BOT",
    }

    state = send_request(socket, join_request)
    print(state["message"])

    while True:
        if state["game_over"]:
            print("Game over.")
            if state["winner"]:
                print(f"Winner: {state['winner']['id']} with score {state['winner']['score']}")
            break

        bot = find_my_player(state)

        if bot is None:
            print("Bot not found in game state.")
            break

        gold_positions = [tuple(pos) for pos in state["gold_positions"]]
        direction = choose_direction_towards_gold(bot, gold_positions)

        request = {
            "action": "MOVE",
            "player_id": BOT_ID,
            "player_type": "BOT",
            "direction": direction,
        }

        state = send_request(socket, request)

        print(
            f"{BOT_ID} moved {direction}. "
            f"Score={bot['score']} Gold left={len(state['gold_positions'])} "
            f"Time left={state['time_left']}"
        )

        # Small delay so the bot is not too fast
        time.sleep(0.8)


if __name__ == "__main__":
    main()  