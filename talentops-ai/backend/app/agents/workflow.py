import hashlib
from app.core.config import settings
from app.core.schemas import ChatResponse, AgentStep, Citation
from app.core.guardrails import validate_output

# Synthetic demo facts. Replace only with approved, access-controlled data sources.
DEMO_METRICS = {
    "total_requests": 128,
    "stages": [
        {"name": "Hiring manager review", "open": 24, "median_days": 8},
        {"name": "Interview feedback", "open": 19, "median_days": 6},
        {"name": "Background verification", "open": 11, "median_days": 5},
    ],
    "offer_accept_rate": 0.82,
    "median_time_to_hire_days": 31,
}

def route_intent(question: str) -> str:
    q = question.lower()
    if any(w in q for w in ["policy", "process", "document", "sop", "guideline"]):
        return "knowledge"
    if any(w in q for w in ["delay", "bottleneck", "hiring", "stage", "conversion", "kpi", "metric", "request"]):
        return "analytics"
    return "general"

async def run_workflow(question: str) -> ChatResponse:
    intent = route_intent(question)
    steps = [AgentStep(agent="Orchestrator", status="completed", detail=f"Routed request as {intent}.")]
    citations: list[Citation] = []

    if settings.demo_mode or settings.llm_provider == "demo":
        if intent == "analytics":
            slowest = max(DEMO_METRICS["stages"], key=lambda s: s["median_days"])
            answer = (
                f"Demo analysis (synthetic data): {DEMO_METRICS['total_requests']} hiring requests are in scope. "
                f"The longest median stage in this sample is {slowest['name']} at {slowest['median_days']} days, "
                f"with {slowest['open']} open items. Offer acceptance is {DEMO_METRICS['offer_accept_rate']:.0%}; "
                f"median time to hire is {DEMO_METRICS['median_time_to_hire_days']} days. "
                "Suggested next step: segment this stage by business unit, role family, and ageing bucket before deciding on an intervention."
            )
            steps.append(AgentStep(agent="Recruitment Analytics Agent", status="completed", detail="Queried the built-in synthetic, read-only metrics dataset."))
        elif intent == "knowledge":
            answer = ("Knowledge agent demo: no policy documents have been indexed yet. "
                      "The RAG ingestion pipeline is the next milestone. Add approved SOPs and policy documents, "
                      "preserve document-level access metadata, and retrieve only passages the signed-in user is allowed to see.")
            steps.append(AgentStep(agent="Knowledge / RAG Agent", status="completed", detail="Returned an honest empty-index response; no sources were fabricated."))
        else:
            answer = ("I can help with recruitment operations analytics and policy knowledge. "
                      "Try asking about hiring delays, stage bottlenecks, time-to-hire, offer acceptance, or recruitment process documentation.")
            steps.append(AgentStep(agent="General Assistant", status="completed", detail="Provided supported capabilities."))
        steps.append(AgentStep(agent="Guardrail Validator", status="completed", detail="Applied output length and demo-safety checks."))
        return ChatResponse(answer=validate_output(answer), intent=intent, agents=steps, citations=citations)

    # Real provider integration is deliberately explicit; no silent fallback to invented answers.
    if not settings.openai_api_key:
        raise RuntimeError("LLM_PROVIDER is enabled but OPENAI_API_KEY is missing")
    from openai import AsyncOpenAI
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    completion = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "You are an enterprise recruitment operations assistant. Do not invent metrics, policies, or sources. State when evidence is unavailable. Do not make hiring decisions or rank candidates."},
            {"role": "user", "content": question},
        ],
        temperature=0.2,
    )
    answer = completion.choices[0].message.content or "I could not generate an answer."
    steps.append(AgentStep(agent="LLM Assistant", status="completed", detail="Generated a response; retrieval/tools are not yet connected in provider mode."))
    steps.append(AgentStep(agent="Guardrail Validator", status="completed", detail="Applied output length and safety checks."))
    return ChatResponse(answer=validate_output(answer), intent=intent, agents=steps)

def cache_key(question: str) -> str:
    return "chat:" + hashlib.sha256(question.strip().lower().encode()).hexdigest()
