'use client';

import { useState, useRef, useEffect } from 'react';
import type { ChatMessage, SuggestedQuestion } from '@/lib/types';
import { MOCK_AI_ANSWERS } from '@/lib/mock-data';
import { Send, Bot, User, Shield, Sparkles } from 'lucide-react';
import { timeAgo } from '@/lib/utils';

interface ChatInterfaceProps {
  suggestedQuestions: SuggestedQuestion[];
}

function TypingIndicator() {
  return (
    <div className="flex items-center gap-1 px-4 py-2">
      <div className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
      <div className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
      <div className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
    </div>
  );
}

function MessageBubble({ msg }: { msg: ChatMessage }) {
  const isUser = msg.role === 'user';
  return (
    <div className={`flex items-start gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 ${isUser ? 'bg-blue-600' : 'bg-slate-800'}`}>
        {isUser ? <User className="w-4 h-4 text-white" /> : <Bot className="w-4 h-4 text-white" />}
      </div>
      <div className={`max-w-[80%] ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-1`}>
        {msg.isLoading ? (
          <div className="bg-white border border-slate-200 rounded-2xl rounded-tl-sm p-3">
            <TypingIndicator />
          </div>
        ) : (
          <div className={`rounded-2xl px-4 py-3 text-sm ${isUser ? 'bg-blue-600 text-white rounded-tr-sm' : 'bg-white border border-slate-200 text-slate-800 rounded-tl-sm'}`}>
            {/* Render markdown-lite: bold */}
            <div className="whitespace-pre-wrap leading-relaxed"
              dangerouslySetInnerHTML={{ __html: msg.content
                .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                .replace(/\n/g, '<br/>')
              }}
            />
          </div>
        )}

        {/* Evidence */}
        {msg.evidence && msg.evidence.length > 0 && (
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-3 w-full">
            <div className="flex items-center gap-1.5 mb-2">
              <Shield className="w-3 h-3 text-emerald-500" />
              <span className="text-xs font-semibold text-slate-700">Evidence used</span>
            </div>
            {msg.evidence.map((e, i) => (
              <div key={i} className="text-xs text-slate-600 flex items-center gap-1 mt-1">
                <span className={`w-1.5 h-1.5 rounded-full inline-block ${e.certified ? 'bg-emerald-400' : 'bg-amber-400'}`} />
                <span className="font-medium">{e.metric}:</span>
                <span>{String(e.value)}</span>
                <span className="text-slate-400">· {e.source} · {timeAgo(e.asOf)}</span>
              </div>
            ))}
          </div>
        )}

        {/* Citations */}
        {msg.citations && msg.citations.length > 0 && (
          <div className="text-xs text-slate-400 pl-1">
            {msg.citations.map((c, i) => (
              <div key={i}>📎 {c}</div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default function ChatInterface({ suggestedQuestions }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content: 'Hi! I\'m the GCC AI Analyst. Ask me anything about your organisation\'s performance, finances, or data quality. I only answer from certified GCC data and always show my sources.',
      timestamp: new Date().toISOString(),
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async (text: string) => {
    if (!text.trim() || loading) return;
    setInput('');
    setLoading(true);

    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };
    const loadingMsg: ChatMessage = {
      id: `l-${Date.now()}`,
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
      isLoading: true,
    };

    setMessages(prev => [...prev, userMsg, loadingMsg]);

    // Simulate API delay
    await new Promise(r => setTimeout(r, 1200 + Math.random() * 800));

    const mockAnswer = MOCK_AI_ANSWERS[text];
    const assistantMsg: ChatMessage = {
      id: `a-${Date.now()}`,
      role: 'assistant',
      content: mockAnswer
        ? mockAnswer.answer
        : `I looked up the available certified metrics for your question. Based on current GCC data:\n\n**Question:** "${text}"\n\nThis query requires data that isn't yet in a certified metric. Please ensure the relevant pipeline has run successfully and metrics are certified before I can answer this accurately.\n\n*Refusing to speculate — no certified data found for this specific query.*`,
      timestamp: new Date().toISOString(),
      evidence: mockAnswer?.evidence,
      citations: mockAnswer?.citations ?? ['GCC Semantic Layer · accessed ' + new Date().toLocaleTimeString()],
    };

    setMessages(prev => prev.filter(m => !m.isLoading).concat(assistantMsg));
    setLoading(false);
  };

  const categoryColor: Record<string, string> = {
    finance: 'bg-blue-50 border-blue-200 text-blue-700',
    workforce: 'bg-purple-50 border-purple-200 text-purple-700',
    data: 'bg-teal-50 border-teal-200 text-teal-700',
    value: 'bg-green-50 border-green-200 text-green-700',
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden flex flex-col" style={{ height: '600px' }}>
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map(msg => <MessageBubble key={msg.id} msg={msg} />)}
        <div ref={bottomRef} />
      </div>

      {/* Suggested questions */}
      <div className="px-4 py-3 border-t border-slate-100 bg-slate-50/50">
        <div className="flex items-center gap-1 mb-2">
          <Sparkles className="w-3 h-3 text-slate-400" />
          <span className="text-xs text-slate-400 font-medium">Suggested questions</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {suggestedQuestions.slice(0, 4).map(q => (
            <button
              key={q.id}
              onClick={() => sendMessage(q.text)}
              disabled={loading}
              className={`text-xs px-3 py-1.5 rounded-full border transition hover:opacity-80 disabled:opacity-40 ${categoryColor[q.category] ?? 'bg-slate-100 border-slate-200 text-slate-700'}`}
            >
              {q.text}
            </button>
          ))}
        </div>
      </div>

      {/* Input */}
      <div className="p-4 border-t border-slate-200 flex gap-3">
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendMessage(input)}
          placeholder="Ask about headcount, close status, pipeline health, cost savings…"
          disabled={loading}
          className="flex-1 px-4 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:opacity-50"
        />
        <button
          onClick={() => sendMessage(input)}
          disabled={loading || !input.trim()}
          className="bg-blue-600 hover:bg-blue-700 text-white p-2.5 rounded-lg transition disabled:opacity-40 disabled:cursor-not-allowed"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
