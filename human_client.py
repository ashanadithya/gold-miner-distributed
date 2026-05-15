# human_client.py
# COIT13229 Applied Distributed Systems - Human Client
# This client connects to the Gold Miner server using ZMQ REQ/REP.

import os
import zmq

SERVER_ADDRESS = "tcp://127.0.0.1:5555"
PLAYER_ID = "human1"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def send_request(socket, request):
    """Send one request and wait for server reply."""
    socket.send_json(request)
    return socket.recv_json()


def draw_map(state, current_player_id):
    """Draw 20x20 text map."""
    map_size = state["map_size"]
    gold_positions = {tuple(pos) for pos in state["gold_positions"]}
    players = state["players"]

    player_positions = {}
    for player in players:
        player_positions[(player["x"], player["y"])] = player

    print("\nGOLD MINER MAP")
    print("=" * 50)

    for y in range(map_size):
        row = ""
        for x in range(map_size):
            if (x, y) in player_positions:
                player = player_positions[(x, y)]

                if player["id"] == current_player_id:
                    row += "H "
                elif player["type"] == "BOT":
                    row += "B "
                else:
                    row += "P "
            elif (x, y) in gold_positions:
                row += "G "
            else:
                row += ". "
        print(row)

    print("=" * 50)


def print_status(state):
    print(f"Message: {state['message']}")
    print(f"Time left: {state['time_left']} seconds")
    print(f"Gold left: {len(state['gold_positions'])}")

    print("\nScores:")
    for player in state["players"]:
        print(
            f"- {player['id']} ({player['type']}): "
            f"Score={player['score']} Position=({player['x']},{player['y']})"
        )

    if state["game_over"]:
        print("\nGAME OVER")
        if state["winner"]:
            print(f"Winner: {state['winner']['id']} with score {state['winner']['score']}")


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect(SERVER_ADDRESS)

    join_request = {
        "action": "JOIN",
        "player_id": PLAYER_ID,
        "player_type": "HUMAN",
    }

    state = send_request(socket, join_request)

    while True:
        clear_screen()
        draw_map(state, PLAYER_ID)
        print_status(state)

        if state["game_over"]:
            break

        print("\nControls:")
        print("W = up")
        print("S = down")
        print("A = left")
        print("D = right")
        print("R = refresh state")
        print("Q = quit")

        choice = input("\nEnter move: ").strip().lower()

        if choice == "q":
            request = {
                "action": "QUIT",
                "player_id": PLAYER_ID,
                "player_type": "HUMAN",
            }
            state = send_request(socket, request)
            print("You quit the game.")
            break

        elif choice == "r":
            request = {
                "action": "GET_STATE",
                "player_id": PLAYER_ID,
                "player_type": "HUMAN",
            }

        elif choice == "w":
            request = {
                "action": "MOVE",
                "player_id": PLAYER_ID,
                "player_type": "HUMAN",
                "direction": "UP",
            }

        elif choice == "s":
            request = {
                "action": "MOVE",
                "player_id": PLAYER_ID,
                "player_type": "HUMAN",
                "direction": "DOWN",
            }

        elif choice == "a":
            request = {
                "action": "MOVE",
                "player_id": PLAYER_ID,
                "player_type": "HUMAN",
                "direction": "LEFT",
            }

        elif choice == "d":
            request = {
                "action": "MOVE",
                "player_id": PLAYER_ID,
                "player_type": "HUMAN",
                "direction": "RIGHT",
            }

        else:
            input("Invalid input. Press Enter to continue...")
            continue

        state = send_request(socket, request)


if __name__ == "__main__":
    main()