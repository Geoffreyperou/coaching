#!/usr/bin/env python3
"""CLI entry point for the Q&A agent."""

import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv is optional; export ANTHROPIC_API_KEY manually if missing

from agent import QAAgent

HELP_TEXT = """
Commandes spéciales :
  reset   — efface l'historique de conversation
  reload  — recharge la base de connaissances depuis le dossier knowledge_base/
  help    — affiche cette aide
  quit    — quitte le programme
"""


def main() -> None:
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Erreur : la variable ANTHROPIC_API_KEY n'est pas définie.")
        print("Ajoutez-la dans un fichier .env ou exportez-la dans votre shell :")
        print("  export ANTHROPIC_API_KEY=sk-ant-...")
        sys.exit(1)

    agent = QAAgent()

    print("╔══════════════════════════════╗")
    print("║       Agent Q&R — Coaching   ║")
    print("╚══════════════════════════════╝")
    chars = len(agent.knowledge)
    status = f"{chars} caractères" if chars else "vide (ajoutez des fichiers dans knowledge_base/)"
    print(f"Base de connaissances : {status}")
    print("Tapez 'help' pour la liste des commandes.\n")

    while True:
        try:
            user_input = input("Vous : ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nAu revoir !")
            break

        if not user_input:
            continue

        match user_input.lower():
            case "quit" | "exit" | "q":
                print("Au revoir !")
                break
            case "reset":
                agent.reset()
                print("Historique effacé.\n")
            case "reload":
                n = agent.reload_knowledge()
                print(f"Base rechargée — {n} caractères.\n")
            case "help":
                print(HELP_TEXT)
            case _:
                print("Agent : ", end="", flush=True)
                print(agent.ask(user_input))
                print()


if __name__ == "__main__":
    main()
