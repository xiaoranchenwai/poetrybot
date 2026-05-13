import { useEffect, useState } from 'react';
import ChatWindow from './components/ChatWindow';
import { Message } from './api/types';

const SESSION_ID = `s_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
const POEM_ID = 'lu_zhai';

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);

  useEffect(() => {
    setMessages([
      {
        id: 'welcome',
        role: 'assistant',
        content:
          '你好，我是你的古诗学习伙伴 🎋\n' +
          '我可以从朗读评价、字词讲解、画面生成、作者背景四个方面陪你学透每一首古诗。',
      },
    ]);
  }, []);

  return (
    <div className="app">
      <header className="topbar">
        <div className="title">古诗学习助教</div>
        <div className="badge">
          <span className="dot" />
          <span>在线</span>
        </div>
      </header>
      <ChatWindow
        sessionId={SESSION_ID}
        poemId={POEM_ID}
        messages={messages}
        setMessages={setMessages}
      />
    </div>
  );
}
