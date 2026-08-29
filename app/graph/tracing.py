import time
import json
from app.db.database import SessionLocal
from app.db.models import AgentTrace


def summarize(value, max_length=300) -> str:
    """Résume une valeur (dict, str, list) en texte tronqué pour stockage."""
    try:
        text = json.dumps(value, ensure_ascii=False, default=str)
    except (TypeError, ValueError):
        text = str(value)
    return text[:max_length] + ("..." if len(text) > max_length else "")


def traced(agent_name: str):
    """Décorateur qui enveloppe un agent LangGraph pour tracer chaque exécution."""
    def decorator(agent_func):
        def wrapped(state):
            start = time.perf_counter()

            input_summary = summarize({
                "student_message": state.get("student_message"),
                "error_type": state.get("error_type"),
                "current_step_index": state.get("current_step_index"),
            })

            result_state = agent_func(state)

            duration_ms = (time.perf_counter() - start) * 1000

            output_summary = summarize({
                "next_agent": result_state.get("next_agent"),
                "error_type": result_state.get("error_type"),
                "is_resolved": result_state.get("is_resolved"),
                "step_validated": result_state.get("step_validated"),
            })

            try:
                db = SessionLocal()
                trace = AgentTrace(
                    thread_id=result_state.get("thread_id", "unknown"),
                    agent_name=agent_name,
                    input_summary=input_summary,
                    output_summary=output_summary,
                    duration_ms=round(duration_ms, 2),
                )
                db.add(trace)
                db.commit()
                db.close()
            except Exception as e:
                print(f"[TRACING] Échec de l'écriture de trace pour {agent_name} : {e}")

            return result_state
        return wrapped
    return decorator