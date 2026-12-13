"""Phase 2 Fix 08: small-answer context optimizations must not hurt deep lessons."""
from backend.app import ollama_client


def test_quick_short_question_uses_smaller_context_and_recent_history(monkeypatch):
    monkeypatch.setattr(ollama_client, "installed_models", lambda: ["llama3.2:3b"])
    history = [{"role": "user", "content": f"Question {i}"} for i in range(8)]
    request = ollama_client.prepare_chat("llama3.2:3b", "chat", "What is a Python function?", "", "Python", history, "quick")
    assert request["options"]["num_ctx"] == 2048
    assert request["options"]["num_predict"] == 550  # Preserve the prior code-example budget
    assert len(request["messages"]) == 6  # system + last four turns + question
    assert "complete fenced code example" in request["messages"][0]["content"]


def test_detailed_keeps_four_k_context_and_eight_history_turns(monkeypatch):
    monkeypatch.setattr(ollama_client, "installed_models", lambda: ["llama3.2:3b"])
    history = [{"role": "user", "content": f"Question {i}"} for i in range(8)]
    request = ollama_client.prepare_chat("llama3.2:3b", "chat", "Explain recursion", "", "Python", history, "detailed")
    assert request["options"]["num_ctx"] == 4096
    assert request["options"]["num_predict"] == 1900
    assert len(request["messages"]) == 10


def test_long_code_keeps_full_context_even_for_quick(monkeypatch):
    monkeypatch.setattr(ollama_client, "installed_models", lambda: ["llama3.2:3b"])
    code = "x = 1\n" * 400
    request = ollama_client.prepare_chat("llama3.2:3b", "explain", "Explain it", code, "Python", [], "quick")
    assert request["options"]["num_ctx"] == 4096


def test_broad_python_operator_questions_keep_reference_context(monkeypatch):
    monkeypatch.setattr(ollama_client, "installed_models", lambda: ["llama3.2:3b"])
    request = ollama_client.prepare_chat("llama3.2:3b", "chat", "Types of Operators in Python", "", "Python", [], "quick")
    assert request["options"]["num_ctx"] == 4096
