# fault_tests.py
# COIT13229 Applied Distributed Systems - Gold Miner Fault Tests
# This file tests normal actions and distributed fault-style situations.
# Make sure server.py is running before running this file.

import time
import zmq

SERVER_ADDRESS = "tcp://127.0.0.1:5555"


def send_request(socket, request):
    """Send one request to the server and wait for reply."""
    socket.send_json(request)
    return socket.recv_json()


def print_result(test_name, passed, details):
    """Print test result in a clear format."""
    status = "PASS" if passed else "FAIL"
    print(f"\n[{status}] {test_name}")
    print(f"Details: {details}")


def create_socket():
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect(SERVER_ADDRESS)
    return socket


def test_join_player():
    socket = create_socket()

    request = {
        "action": "JOIN",
        "player_id": "test_player",
        "player_type": "HUMAN",
    }

    response = send_request(socket, request)

    passed = response["success"] is True
    print_result(
        "Test 1 - Join Player",
        passed,
        response["message"],
    )


def test_invalid_direction():
    socket = create_socket()

    # Join first
    send_request(
        socket,
        {
            "action": "JOIN",
            "player_id": "invalid_direction_player",
            "player_type": "HUMAN",
        },
    )

    # Send invalid movement direction
    response = send_request(
        socket,
        {
            "action": "MOVE",
            "player_id": "invalid_direction_player",
            "player_type": "HUMAN",
            "direction": "JUMP",
        },
    )

    passed = response["success"] is False
    print_result(
        "Test 2 - Invalid Direction",
        passed,
        response["message"],
    )


def test_unknown_player_move():
    socket = create_socket()

    response = send_request(
        socket,
        {
            "action": "MOVE",
            "player_id": "ghost_player",
            "player_type": "HUMAN",
            "direction": "UP",
        },
    )

    passed = response["success"] is False
    print_result(
        "Test 3 - Unknown Player Move",
        passed,
        response["message"],
    )


def test_repeated_actions():
    socket = create_socket()

    player_id = "repeated_action_player"

    send_request(
        socket,
        {
            "action": "JOIN",
            "player_id": player_id,
            "player_type": "HUMAN",
        },
    )

    success_count = 0

    for i in range(5):
        response = send_request(
            socket,
            {
                "action": "MOVE",
                "player_id": player_id,
                "player_type": "HUMAN",
                "direction": "RIGHT",
            },
        )

        if response["success"]:
            success_count += 1

        time.sleep(0.2)

    passed = success_count > 0
    print_result(
        "Test 4 - Repeated Action Messages",
        passed,
        f"{success_count}/5 movement requests were accepted",
    )


def test_client_quit_crash_simulation():
    socket = create_socket()

    player_id = "crash_test_bot"

    send_request(
        socket,
        {
            "action": "JOIN",
            "player_id": player_id,
            "player_type": "BOT",
        },
    )

    response = send_request(
        socket,
        {
            "action": "QUIT",
            "player_id": player_id,
            "player_type": "BOT",
        },
    )

    players = response["players"]

    crashed_player = None
    for player in players:
        if player["id"] == player_id:
            crashed_player = player
            break

    passed = crashed_player is not None and crashed_player["alive"] is False

    print_result(
        "Test 5 - Client Crash / Quit Simulation",
        passed,
        f"{player_id} alive status = {crashed_player['alive'] if crashed_player else 'not found'}",
    )


def test_consistency_gold_count_never_increases():
    socket = create_socket()

    player_id = "consistency_test_player"

    state = send_request(
        socket,
        {
            "action": "JOIN",
            "player_id": player_id,
            "player_type": "HUMAN",
        },
    )

    old_gold_count = len(state["gold_positions"])
    valid = True

    directions = ["UP", "DOWN", "LEFT", "RIGHT", "UP", "RIGHT", "DOWN"]

    for direction in directions:
        state = send_request(
            socket,
            {
                "action": "MOVE",
                "player_id": player_id,
                "player_type": "HUMAN",
                "direction": direction,
            },
        )

        new_gold_count = len(state["gold_positions"])

        # Gold count should stay the same or decrease.
        # It should never increase during normal movement.
        if new_gold_count > old_gold_count:
            valid = False

        old_gold_count = new_gold_count

        time.sleep(0.2)

    print_result(
        "Test 6 - Consistency: Gold Count Never Increases",
        valid,
        f"Final gold count = {old_gold_count}",
    )


def test_lag_simulation():
    socket = create_socket()

    player_id = "lag_test_player"

    send_request(
        socket,
        {
            "action": "JOIN",
            "player_id": player_id,
            "player_type": "HUMAN",
        },
    )

    print("\nStarting lag simulation...")
    print("This test delays requests to imitate slow network messages.")

    directions = ["RIGHT", "RIGHT", "DOWN", "DOWN"]

    for direction in directions:
        time.sleep(1.0)  # simulated network lag

        response = send_request(
            socket,
            {
                "action": "MOVE",
                "player_id": player_id,
                "player_type": "HUMAN",
                "direction": direction,
            },
        )

        print(f"Delayed action {direction}: {response['message']}")

    print_result(
        "Test 7 - Network Lag Simulation",
        True,
        "Server continued processing delayed messages without crashing",
    )


def test_server_state_response():
    socket = create_socket()

    response = send_request(
        socket,
        {
            "action": "GET_STATE",
            "player_id": "tester",
            "player_type": "TEST",
        },
    )

    required_keys = [
        "success",
        "message",
        "map_size",
        "players",
        "gold_positions",
        "time_left",
        "game_over",
        "winner",
    ]

    missing_keys = []

    for key in required_keys:
        if key not in response:
            missing_keys.append(key)

    passed = len(missing_keys) == 0

    print_result(
        "Test 8 - Server State Response Format",
        passed,
        f"Missing keys: {missing_keys}" if missing_keys else "All required keys exist",
    )


def main():
    print("Gold Miner Fault Test Runner")
    print("=" * 50)
    print("IMPORTANT: Run server.py before running this file.")
    print("=" * 50)

    time.sleep(1)

    test_join_player()
    test_invalid_direction()
    test_unknown_player_move()
    test_repeated_actions()
    test_client_quit_crash_simulation()
    test_consistency_gold_count_never_increases()
    test_lag_simulation()
    test_server_state_response()

    print("\n" + "=" * 50)
    print("All fault tests finished.")
    print("=" * 50)


if __name__ == "__main__":
    main()