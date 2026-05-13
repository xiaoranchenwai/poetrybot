export interface ChatStreamEvent {
  type: 'intent' | 'delta' | 'done' | 'error';
  text?: string;
  value?: string;
  message?: string;
}

export interface ScoreItem {
  name: string;
  value: number;
}

export interface ScoreResult {
  total: number;
  grade: string;
  accuracy: number;
  fluency: number;
  rhythm: number;
  emotion: number;
  items: ScoreItem[];
  tip: string;
}

export interface VideoTask {
  task_id: string;
  status: 'pending' | 'in_queue' | 'generating' | 'done' | 'failed' | 'unknown';
  video_url?: string;
  progress?: number;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  type?: 'text' | 'voice' | 'score' | 'video';
  meta?: any;
}
