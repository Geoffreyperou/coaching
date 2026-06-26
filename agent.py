import os
from pathlib import Path
from anthropic import Anthropic


class QAAgent:
    """Q&A agent that answers questions based on a local knowledge base."""

    _SYSTEM_PROMPT = """Tu es un assistant Q&R expert. Tu as accès à une base de connaissances fournie ci-dessous.

Réponds aux questions en t'appuyant principalement sur le contenu de la base de connaissances.
Si une question ne peut pas être répondue à partir de la base de connaissances, dis-le clairement,
puis apporte une aide générale si c'est approprié.

Sois précis, concis et utile. Réponds dans la langue de l'utilisateur.

Base de connaissances :
{knowledge}"""

    def __init__(self, knowledge_dir: str = "knowledge_base", model: str = "claude-sonnet-4-6"):
        self.client = Anthropic()
        self.model = model
        self.knowledge_dir = Path(knowledge_dir)
        self.knowledge = self._load_knowledge()
        self.history: list[dict] = []

    # ------------------------------------------------------------------
    # Knowledge base
    # ------------------------------------------------------------------

    def _load_knowledge(self) -> str:
        if not self.knowledge_dir.exists():
            self.knowledge_dir.mkdir(parents=True)
            return ""

        documents = []
        extensions = {".txt", ".md"}
        for path in sorted(self.knowledge_dir.rglob("*")):
            if path.is_file() and path.suffix.lower() in extensions:
                content = path.read_text(encoding="utf-8").strip()
                if content:
                    relative = path.relative_to(self.knowledge_dir)
                    documents.append(f"=== {relative} ===\n{content}")

        return "\n\n".join(documents)

    def reload_knowledge(self) -> int:
        self.knowledge = self._load_knowledge()
        return len(self.knowledge)

    # ------------------------------------------------------------------
    # Conversation
    # ------------------------------------------------------------------

    def ask(self, question: str) -> str:
        self.history.append({"role": "user", "content": question})

        knowledge_block = self.knowledge or "(vide — ajoutez des fichiers .txt ou .md dans knowledge_base/)"
        system = self._SYSTEM_PROMPT.format(knowledge=knowledge_block)

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=system,
            messages=self.history,
        )

        answer = response.content[0].text
        self.history.append({"role": "assistant", "content": answer})
        return answer

    def reset(self) -> None:
        self.history = []
