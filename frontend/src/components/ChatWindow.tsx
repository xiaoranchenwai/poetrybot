/**
 * 主对话窗口
 * - 文字输入：调用 chatStream（SSE 流式渲染）
 * - 麦克风：录音后调用 evaluateReading
 * - 🎬 按钮：触发 generateVideo + 轮询
 */
import { useEffect, useRef, useState } from 'react';
import { Message } from '../api/types';
import {
  chatStream,
  evaluateReading,
  generateVideo,
  pollVideoStatus,
} from '../api/client';
import MessageBubble from './MessageBubble';
import VoiceRecorder from './VoiceRecorder';
import ScoreCard from './ScoreCard';
import VideoCard from './VideoCard';

interface Props {
  sessionId: string;
  poemId: string;
  messages: Message[];
  setMessages: React.Dispatch<React.SetStateAction<Message[]>>;
}

export default function ChatWindow({
  sessionId,
  poemId,
  messages,
  setMessages,
}: Props) {
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: 'smooth',
    });
  }, [messages]);

  /** 文字提问（SSE 流式渲染） */
  const handleSend = async () => {
    const text = input.trim();
    if (!text || busy) return;
    setInput('');
    setBusy(true);

    const userMsg: Message = { id: `u_${Date.now()}`, role: 'user', content: text };
    const aiId = `a_${Date.now()}`;
    setMessages((prev) => [
      ...prev,
      userMsg,
      { id: aiId, role: 'assistant', content: '' },
    ]);

    try {
      await chatStream(text, sessionId, poemId, (evt) => {
        if (evt.type === 'delta' && evt.text) {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === aiId ? { ...m, content: m.content + evt.text! } : m,
            ),
          );
        }
      });
    } catch (e) {
      console.error(e);
      setMessages((prev) =>
        prev.map((m) =>
          m.id === aiId
            ? { ...m, content: '抱歉，AI 服务暂时不可用，请稍后重试。' }
            : m,
        ),
      );
    } finally {
      setBusy(false);
    }
  };

  /** 录音 → 4 维评分 */
  const handleVoice = async (blob: Blob) => {
    setBusy(true);
    setMessages((prev) => [
      ...prev,
      {
        id: `u_v_${Date.now()}`,
        role: 'user',
        content: '[语音消息]',
        type: 'voice',
        meta: { url: URL.createObjectURL(blob) },
      },
    ]);

    try {
      const score = await evaluateReading(blob, sessionId, poemId);
      setMessages((prev) => [
        ...prev,
        {
          id: `a_score_${Date.now()}`,
          role: 'assistant',
          content: '朗读已收到，我做了多维分析 📊',
          type: 'score',
          meta: score,
        },
      ]);
    } catch (e) {
      console.error(e);
    } finally {
      setBusy(false);
    }
  };

  /** 触发视频生成 + 轮询 */
  const handleGenerateVideo = async () => {
    setBusy(true);
    const placeholderId = `a_v_${Date.now()}`;
    setMessages((prev) => [
      ...prev,
      {
        id: placeholderId,
        role: 'assistant',
        content: '正在为你生成诗境视频 🎬',
        type: 'video',
        meta: { status: 'pending', progress: 0 },
      },
    ]);

    try {
      const { task_id } = await generateVideo(poemId, sessionId);
      await pollVideoStatus(task_id, (status) => {
        setMessages((prev) =>
          prev.map((m) =>
            m.id === placeholderId ? { ...m, meta: status } : m,
          ),
        );
      });
    } catch (e) {
      console.error(e);
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <div className="messages" ref={scrollRef}>
        {messages.map((m) => {
          if (m.type === 'score') return <ScoreCard key={m.id} message={m} />;
          if (m.type === 'video') return <VideoCard key={m.id} message={m} />;
          return <MessageBubble key={m.id} message={m} />;
        })}
      </div>

      <div className="input-bar">
        <VoiceRecorder onRecorded={handleVoice} disabled={busy} />
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') handleSend();
          }}
          placeholder="向小智提问..."
          disabled={busy}
        />
        <button
          onClick={handleSend}
          disabled={busy || !input.trim()}
          className="send"
        >
          ➤
        </button>
        <button
          onClick={handleGenerateVideo}
          disabled={busy}
          className="video-btn"
          title="生成诗境视频"
        >
          🎬
        </button>
      </div>
    </>
  );
}
