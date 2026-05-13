/**
 * 后端 API 客户端
 * - chatStream: SSE 流式对话
 * - evaluateReading: 上传录音 → 4 维评分
 * - generateVideo / pollVideoStatus: 提交诗境视频任务并轮询
 */
import axios from 'axios';
import { ChatStreamEvent, ScoreResult, VideoTask } from './types';

const API_BASE = import.meta.env.VITE_API_BASE || '';

/**
 * 流式对话（基于 fetch 解析 SSE 行）
 */
export async function chatStream(
  message: string,
  sessionId: string,
  poemId: string,
  onEvent: (e: ChatStreamEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const form = new FormData();
  form.append('message', message);
  form.append('session_id', sessionId);
  form.append('poem_id', poemId);

  const resp = await fetch(`${API_BASE}/api/chat/stream`, {
    method: 'POST',
    body: form,
    signal,
  });
  if (!resp.ok || !resp.body) {
    throw new Error(`Chat 请求失败: ${resp.status}`);
  }

  const reader = resp.body.getReader();
  const decoder = new TextDecoder('utf-8');
  let buffer = '';

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const lines = buffer.split('\n');
    buffer = lines.pop() || '';
    for (const line of lines) {
      if (!line.startsWith('data: ')) continue;
      try {
        const evt = JSON.parse(line.slice(6)) as ChatStreamEvent;
        onEvent(evt);
        if (evt.type === 'done') return;
      } catch {
        // 静默忽略坏帧
      }
    }
  }
}

/**
 * 上传录音 → 后端 ASR + 4 维评分
 */
export async function evaluateReading(
  audioBlob: Blob,
  sessionId: string,
  poemId: string,
): Promise<ScoreResult> {
  const form = new FormData();
  form.append('audio', audioBlob, 'reading.webm');
  form.append('session_id', sessionId);
  form.append('poem_id', poemId);

  const resp = await axios.post<ScoreResult>(
    `${API_BASE}/api/audio/evaluate`,
    form,
    { headers: { 'Content-Type': 'multipart/form-data' } },
  );
  return resp.data;
}

/**
 * 提交诗境视频生成任务（异步）
 */
export async function generateVideo(
  poemId: string,
  sessionId: string,
): Promise<{ task_id: string }> {
  const form = new FormData();
  form.append('poem_id', poemId);
  form.append('session_id', sessionId);
  const resp = await axios.post<{ task_id: string }>(
    `${API_BASE}/api/video/generate`,
    form,
  );
  return resp.data;
}

/**
 * 轮询视频任务状态，直到 done / failed
 */
export async function pollVideoStatus(
  taskId: string,
  onUpdate: (status: VideoTask) => void,
  pollInterval = 3000,
): Promise<VideoTask> {
  while (true) {
    const resp = await axios.get<VideoTask>(
      `${API_BASE}/api/video/status/${taskId}`,
    );
    onUpdate(resp.data);
    if (resp.data.status === 'done' || resp.data.status === 'failed') {
      return resp.data;
    }
    await new Promise((r) => setTimeout(r, pollInterval));
  }
}
