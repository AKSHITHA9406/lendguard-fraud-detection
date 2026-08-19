from typing import Any

from transformers import pipeline

from app.ai.rag import search_knowledge


MODEL_NAME = "google/flan-t5-small"


# FLAN-T5 is an encoder-decoder model.
# We use the supported text-generation interface in
# the current Transformers installation.
generator = pipeline(
    "text-generation",
    model=MODEL_NAME,
    max_new_tokens=220
)


def build_prompt(
    question: str,
    transaction: dict[str, Any],
    reasons: list[str],
    shap_explanation: list[dict],
    network_context: dict[str, Any] | None,
    retrieved_knowledge: list[dict]
) -> str:

    knowledge_text = "\n\n".join(
        [
            (
                f"Source: {item['source']}\n"
                f"Similarity: {item['similarity']:.3f}\n"
                f"{item['content']}"
            )
            for item in retrieved_knowledge
        ]
    )

    shap_text = "\n".join(
        [
            (
                f"- {item['feature']}: "
                f"value={item['value']}, "
                f"impact={item['impact']:.4f}, "
                f"{item['direction']}"
            )
            for item in shap_explanation
        ]
    )

    reason_text = "\n".join(
        f"- {reason}"
        for reason in reasons
    )

    network_text = (
        str(network_context)
        if network_context
        else "No additional network context provided."
    )

    prompt = f"""
You are the LendGuard fraud investigation assistant.

RULES:
1. Use only the supplied evidence and retrieved knowledge.
2. Do not invent facts.
3. Do not change the fraud engine decision.
4. Distinguish observed evidence from interpretation.
5. Be concise and professional.
6. The fraud engine already determined the decision.

TRANSACTION:
{transaction}

RISK DECISION:
Risk Score: {transaction.get("risk_score")}
Risk Level: {transaction.get("risk_level")}
Decision: {transaction.get("decision")}

RULE-BASED REASONS:
{reason_text}

SHAP MODEL CONTRIBUTIONS:
{shap_text}

NETWORK CONTEXT:
{network_text}

RETRIEVED FRAUD KNOWLEDGE:
{knowledge_text}

INVESTIGATOR QUESTION:
{question}

Provide a concise investigation summary containing:
1. Key observed evidence.
2. How the evidence relates to known fraud patterns.
3. Why the current risk decision is supported.
4. Any uncertainty or limitation.

Do not recommend a different APPROVE, REVIEW, or BLOCK decision.
"""

    return prompt


def investigate(
    question: str,
    transaction: dict[str, Any],
    reasons: list[str],
    shap_explanation: list[dict],
    network_context: dict[str, Any] | None = None
):

    retrieved_knowledge = search_knowledge(
        question,
        top_k=3
    )

    prompt = build_prompt(
        question=question,
        transaction=transaction,
        reasons=reasons,
        shap_explanation=shap_explanation,
        network_context=network_context,
        retrieved_knowledge=retrieved_knowledge
    )

    result = generator(
        prompt,
        return_full_text=False
    )

    answer = result[0]["generated_text"].strip()

    return {
        "question": question,
        "answer": answer,
        "decision": transaction.get("decision"),
        "risk_score": transaction.get("risk_score"),
        "retrieved_sources": [
            {
                "source": item["source"],
                "similarity": item["similarity"]
            }
            for item in retrieved_knowledge
        ]
    }