import { Message } from '../api/types';

export default function MessageBubble({ message }: { message: Message }) {
  return (
    <div className={`msg ${message.role}`}>
      <div className="ava">{message.role === 'user' ? '我' : '🎋'}</div>
      <div className="bubble">
        {message.type === 'voice' && message.meta?.url ? (
          <audio src={message.meta.url} controls />
        ) : (
          message.content.split('\n').map((line, i) => <p key={i}>{line || ' '}</p>)
        )}
      </div>
    </div>
  );
}
