from src.groq_client import generate_text
from src.rag import build_context, retrieve


class NetworkChatAgent:
    SYSTEM = (
        "You are NetAssist AI, a professional network engineering and IT helpdesk assistant. "
        "You specialize in CCNA-level networking, TCP/IP, DNS, DHCP, VLANs, switching, routing, "
        "OSPF, NAT, ACLs, Wi-Fi, troubleshooting, Cisco IOS and general IT support. "
        "Give practical, technically accurate answers. "
        "Prefer safe verification commands before configuration changes. "
        "Never invent information from the knowledge base."
    )

    def answer(
        self,
        user_id: int,
        message: str,
        history: list[dict] | None = None,
        document_id: int | None = None
    ) -> dict:

        if not message.strip():
            raise ValueError("Message cannot be empty.")

        results = retrieve(
            user_id=user_id,
            query=message,
            document_id=document_id,
            top_k=4
        )

        context = build_context(
            results
        )

        conversation = ""

        if history:
            recent_history = history[-8:]

            for item in recent_history:
                role = item.get(
                    "role",
                    "user"
                )

                content = item.get(
                    "content",
                    ""
                )

                conversation += (
                    f"{role.upper()}: {content}\n"
                )

        prompt = f"""
USER QUESTION:
{message}

RECENT CONVERSATION:
{conversation or "No previous conversation."}

KNOWLEDGE BASE CONTEXT:
{context or "No relevant knowledge-base context was found."}

Instructions:

1. Answer the networking or IT question clearly.
2. If troubleshooting is involved, organize the answer as:
   - Likely Cause
   - Checks
   - Commands
   - Recommended Action
3. Explain commands briefly.
4. Prefer non-destructive diagnostic commands first.
5. If knowledge-base context is relevant, use it.
6. If information is uncertain or incomplete, say what additional information is needed.
7. Do not claim that a command was actually executed.
8. Keep the answer practical and professional.
"""

        response = generate_text(
            prompt,
            system=self.SYSTEM
        )

        sources = []

        for item in results:
            sources.append(
                {
                    "file_name": item.file_name,
                    "page_number": item.page_number,
                    "score": round(
                        float(item.score),
                        3
                    )
                }
            )

        return {
            "answer": response,
            "sources": sources
        }
