/**
 * AI 生成视频卡片
 * - 任务进行中：显示半透明蒙层 + Spinner + 进度
 * - 任务完成：显示 <video> 标签播放
 */
import { Message, VideoTask } from '../api/types';

export default function VideoCard({ message }: { message: Message }) {
  const task = message.meta as VideoTask;
  if (!task) return null;

  const generating =
    task.status === 'pending' ||
    task.status === 'in_queue' ||
    task.status === 'generating';

  const progress = task.progress ?? 0;

  return (
    <div className="msg assistant">
      <div className="ava">🎋</div>
      <div className="bubble">
        <p>{message.content}</p>

        <div className="video-card">
          <div className="ai-badge">🎬 AI 生成视频</div>

          {generating ? (
            <div className="gen-overlay">
              <div className="spinner" />
              <div>视频生成中…</div>
              <div className="prog">{progress}%</div>
            </div>
          ) : task.status === 'done' && task.video_url ? (
            <video src={task.video_url} controls autoPlay playsInline />
          ) : (
            <div className="gen-overlay">视频生成失败，请重试</div>
          )}
        </div>
      </div>
    </div>
  );
}
