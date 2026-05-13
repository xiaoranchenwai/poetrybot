/**
 * 朗读评分卡片：
 * - SVG 圆环显示综合分
 * - 4 维进度条（准确度 / 流畅度 / 节奏感 / 情感表达）
 * - 改进建议
 */
import { Message, ScoreResult } from '../api/types';

export default function ScoreCard({ message }: { message: Message }) {
  const score = message.meta as ScoreResult;
  if (!score || !score.items) return null;

  const CIRC = 200;
  const offset = CIRC - (score.total / 100) * CIRC;

  return (
    <div className="msg assistant">
      <div className="ava">🎋</div>
      <div className="bubble">
        <p>{message.content}</p>

        <div className="score-card">
          <div className="head">
            <span className="title">📊 朗读综合评估</span>
            <span className="grade">{score.grade}</span>
          </div>

          <div className="body">
            <div className="ring">
              <svg viewBox="0 0 80 80">
                <circle cx="40" cy="40" r="32" className="bg" />
                <circle
                  cx="40"
                  cy="40"
                  r="32"
                  className="fg"
                  style={{ strokeDashoffset: offset }}
                />
              </svg>
              <div className="num">
                <b>{score.total}</b>
                <small>综合分</small>
              </div>
            </div>

            <div className="bars">
              {score.items.map((it) => (
                <div key={it.name} className="bar-row">
                  <div className="bar-label">
                    <span>{it.name}</span>
                    <b>{it.value}</b>
                  </div>
                  <div className="bar-track">
                    <div
                      className="bar-fill"
                      style={{ width: `${it.value}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {score.tip && (
            <div className="tip-box">
              <b>💡 改进建议：</b>
              {score.tip}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
