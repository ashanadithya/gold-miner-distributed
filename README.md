# Distributed Gold Miner Game

## COIT13229 Applied Distributed Systems - Assignment 2 Project (12284816)

This project is a Python-based distributed Gold Miner game. It uses a client/server architecture where a human player and bot players connect to a central game server. The server stores the official game state and processes player actions one at a time.

## Main Features

- Text-based 20x20 Gold Miner map
- Human player client
- Bot player clients
- Random gold placement
- Player movement: up, down, left, right
- Automatic gold collection
- Score tracking
- Game timer
- Server-side event logging
- Fault testing script

## Technologies Used

- Python
- ZeroMQ / pyzmq
- Client-server architecture
- REQ/REP message pattern
- Python threading for bot/testing behaviour

## Project Files

| File | Purpose |
|---|---|
| `server.py` | Runs the main game server and stores official game state |
| `human_client.py` | Runs the human player client |
| `bot_client.py` | Runs an automated bot player |
| `fault_tests.py` | Runs normal and distributed fault-style tests |
| `README.md` | Explains how to run the project |

## Installation

Install the required Python package:

```bash
python -m pip install pyzmq