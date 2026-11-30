import React, { useEffect, useState } from "react";
import { Bot, Info, Send, Sparkles, User } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

function FormattedMessage({ text }) {
  // Simple clean line renderer supporting **bold** and bullet lines safely without raw HTML injection
  const lines = (text || "").split("\n");
  return (
    <div className="space-y-1.5 text-sm leading-relaxed">
      {lines.map((line, i) => {
        if (!line.trim()) return <div key={i} className="h-1" />;
        const parts = line.split(/(\*\*[^*]+\*\*)/g);
        return (
          <p key={i} className={line.startsWith("- ") ? "pl-3" : ""}>
            {parts.map((part, j) =>
              part.startsWith("**") && part.endsWith("**") ? (
                <strong key={j} className="font-semibold">
                  {part.slice(2, -2)}
                </strong>
              ) : (
                <span key={j}>{part}</span>
              )
            )}
          </p>
        );
      })}
    </div>
  );
}

export default function AdvisorPage() {
  const { selectedFY, showToast } = useAuth();
  const [messages, setMessages] = useState([]);
  const [followups, setFollowups] = useState([]);
  const [meta, setMeta] = useState(null);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);

  useEffect(() => {
    setMessages([]);
    setSending(true);
    api
      .askAdvisor({ financial_year: selectedFY, question: "" })
      .then((res) => {
        setMeta({
          provider_label: res.provider_label,
          disclaimer: res.disclaimer,
          is_external_ai_connected: res.is_external_ai_connected,
        });
        setFollowups(res.suggested_followups || []);
        setMessages([{ id: "init", role: "assistant", text: res.reply }]);
      })
      .catch((err) => showToast(err.message || "Could not reach AI Tax Advisor", "error"))
      .finally(() => setSending(false));
  }, [selectedFY, showToast]);

  const sendQuestion = async (questionText) => {
    const q = questionText.trim();
    if (!q || sending) return;

    const userMsg = { id: `u-${Date.now()}`, role: "user", text: q };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setSending(true);

    try {
      const res = await api.askAdvisor({ financial_year: selectedFY, question: q });
      setFollowups(res.suggested_followups || []);
      setMessages((prev) => [
        ...prev,
        { id: `a-${Date.now()}`, role: "assistant", text: res.reply },
      ]);
    } catch (err) {
      showToast(err.message || "Advisor request failed.", "error");
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="mx-auto flex max-w-4xl flex-col space-y-5">
      <div>
        <h1 className="font-display text-2xl font-bold text-navy-900">
          AI Tax Advisor ({selectedFY})
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Ask questions about your entered income, HRA, deductions, capital gains, or regime choice.
        </p>
      </div>

      {/* Transparent Mock Mode Banner */}
      <div className="rounded-2xl border border-indigo-200 bg-indigo-50/80 px-4 py-3 text-xs text-indigo-950">
        <div className="flex items-start gap-2.5">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600" />
          <div>
            <p className="font-bold">
              {meta?.provider_label || "Mock Tax Advisor (Offline Rule-Aware Simulation — No External AI API Connected)"}
            </p>
            <p className="mt-0.5 text-indigo-800">
              {meta?.disclaimer ||
                "Answers are generated locally by the isolated AI service layer from your deterministic tax calculations. External AI providers can be plugged in via backend environment variables without modifying UI or tax logic."}
            </p>
          </div>
        </div>
      </div>

      {/* Chat Thread */}
      <div className="card-surface flex min-h-[420px] flex-col overflow-hidden">
        <div className="flex-1 space-y-4 overflow-y-auto p-5 sm:p-6">
          {messages.map((msg) => {
            const isUser = msg.role === "user";
            return (
              <div
                key={msg.id}
                className={`flex items-start gap-3 ${isUser ? "justify-end" : "justify-start"}`}
              >
                {!isUser && (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white">
                    <Bot className="h-4 w-4" />
                  </div>
                )}
                <div
                  className={`max-w-[82%] rounded-2xl px-4 py-3 ${
                    isUser
                      ? "bg-navy-800 text-white"
                      : "border border-slate-200 bg-slate-50 text-slate-800"
                  }`}
                >
                  <FormattedMessage text={msg.text} />
                </div>
                {isUser && (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-slate-200 text-slate-700">
                    <User className="h-4 w-4" />
                  </div>
                )}
              </div>
            );
          })}
          {sending && (
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <Sparkles className="h-4 w-4 animate-pulse text-indigo-500" />
              Analyzing your {selectedFY} figures...
            </div>
          )}
        </div>

        {/* Suggested prompts */}
        {followups.length > 0 && (
          <div className="flex flex-wrap gap-2 border-t border-slate-100 bg-slate-50/70 px-5 py-3">
            {followups.map((prompt) => (
              <button
                key={prompt}
                type="button"
                disabled={sending}
                onClick={() => sendQuestion(prompt)}
                className="rounded-full border border-indigo-200 bg-white px-3 py-1.5 text-xs font-medium text-indigo-700 transition hover:bg-indigo-50 disabled:opacity-50"
              >
                {prompt}
              </button>
            ))}
          </div>
        )}

        {/* Composer */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendQuestion(input);
          }}
          className="flex items-center gap-3 border-t border-slate-200 bg-white p-4"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about Old vs New regime, HRA, 80CCD(2), 80C, or tax savings..."
            className="input-field flex-1"
          />
          <button type="submit" disabled={sending || !input.trim()} className="btn-primary px-4 py-2.5">
            <Send className="h-4 w-4" />
            <span className="hidden sm:inline">Ask</span>
          </button>
        </form>
      </div>
    </div>
  );
}
