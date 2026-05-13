/**
 * 语音录制按钮（基于 MediaRecorder API）
 * 点击开始录音，再次点击停止并把 webm Blob 抛给上层。
 */
import { useRef, useState } from 'react';

interface Props {
  onRecorded: (blob: Blob) => void;
  disabled?: boolean;
}

export default function VoiceRecorder({ onRecorded, disabled }: Props) {
  const [recording, setRecording] = useState(false);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  const start = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      chunksRef.current = [];

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };
      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
        onRecorded(blob);
        stream.getTracks().forEach((t) => t.stop());
      };

      recorder.start();
      recorderRef.current = recorder;
      setRecording(true);
    } catch (e) {
      console.error('麦克风权限被拒绝', e);
      alert('请允许麦克风访问以进行朗读评价');
    }
  };

  const stop = () => {
    recorderRef.current?.stop();
    recorderRef.current = null;
    setRecording(false);
  };

  return (
    <button
      className={`mic-btn ${recording ? 'recording' : ''}`}
      onClick={recording ? stop : start}
      disabled={disabled}
      title={recording ? '点击结束录音' : '点击开始录音'}
    >
      {recording ? '⏹' : '🎙️'}
    </button>
  );
}
