import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft, Download, Mail, Play, RefreshCw,
  Clock, CheckCircle, AlertCircle, Sparkles,
  Lightbulb, Users, Music, Gamepad2, Laugh
} from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeRaw from 'rehype-raw';
import {
  getMeeting, getProcessingStatus, downloadMarkdown,
  downloadHtml, sendEmail, regenerateAnalysis
} from '../services/api';

export default function MeetingDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [meeting, setMeeting] = useState(null);
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showEmailModal, setShowEmailModal] = useState(false);
  const [emailTo, setEmailTo] = useState('');
  const [emailSubject, setEmailSubject] = useState('');
  const [emailSending, setEmailSending] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    loadMeeting();
    const interval = setInterval(loadStatus, 2000);
    return () => clearInterval(interval);
  }, [id]);

  const loadMeeting = async () => {
    try {
      const response = await getMeeting(id);
      setMeeting(response.data);
      if (response.data.title && !emailSubject) {
        setEmailSubject(`【复盘纪要】${response.data.title}`);
      }
    } catch (error) {
      console.error('Failed to load meeting:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadStatus = async () => {
    try {
      const response = await getProcessingStatus(id);
      setStatus(response.data);
      if (response.data.status === 'completed') {
        loadMeeting();
      }
    } catch (error) {
      console.error('Failed to load status:', error);
    }
  };

  const handleSendEmail = async () => {
    if (!emailTo) {
      alert('请输入收件人邮箱');
      return;
    }

    setEmailSending(true);
    try {
      const toEmails = emailTo.split(',').map(e => e.trim()).filter(e => e);
      await sendEmail(id, {
        to_emails: toEmails,
        subject: emailSubject,
        meeting_id: id
      });
      alert('邮件发送成功！');
      setShowEmailModal(false);
    } catch (error) {
      console.error('Failed to send email:', error);
      alert('邮件发送失败，请重试');
    } finally {
      setEmailSending(false);
    }
  };

  const handleRegenerate = async () => {
    try {
      await regenerateAnalysis(id);
      await loadMeeting();
      alert('分析已重新生成！');
    } catch (error) {
      console.error('Failed to regenerate:', error);
      alert('重新生成失败，请重试');
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-primary-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  if (!meeting) {
    return (
      <div className="text-center py-20">
        <AlertCircle className="w-16 h-16 text-gray-400 mx-auto mb-4" />
        <p className="text-gray-600 mb-4">未找到该会议记录</p>
        <button
          onClick={() => navigate('/')}
          className="px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition-colors"
        >
          返回首页
        </button>
      </div>
    );
  }

  const isProcessing = status?.status === 'processing';
  const isCompleted = status?.status === 'completed' || meeting.analysis;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate('/')}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-800">{meeting.title}</h1>
            <p className="text-sm text-gray-500">
              {new Date(meeting.date).toLocaleString('zh-CN')}
            </p>
          </div>
        </div>
        <div className="flex items-center space-x-3">
          {isCompleted && (
            <>
              <button
                onClick={() => navigate(`/player/${id}`)}
                className="flex items-center space-x-2 px-4 py-2 bg-primary-100 text-primary-700 rounded-lg hover:bg-primary-200 transition-colors"
              >
                <Play className="w-4 h-4" />
                <span>视频回放</span>
              </button>
              <button
                onClick={() => downloadMarkdown(id)}
                className="flex items-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
              >
                <Download className="w-4 h-4" />
                <span className="hidden sm:inline">下载Markdown</span>
              </button>
              <button
                onClick={() => setShowEmailModal(true)}
                className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-primary-500 to-accent-500 text-white rounded-lg hover:from-primary-600 hover:to-accent-600 transition-all"
              >
                <Mail className="w-4 h-4" />
                <span className="hidden sm:inline">发送邮件</span>
              </button>
            </>
          )}
        </div>
      </div>

      {isProcessing && (
        <div className="bg-blue-50 border border-blue-200 rounded-xl p-6">
          <div className="flex items-center space-x-4">
            <div className="relative">
              <Clock className="w-8 h-8 text-blue-500 animate-spin" />
              <div className="absolute inset-0 w-8 h-8 border-2 border-blue-300 rounded-full animate-ping opacity-50" />
            </div>
            <div className="flex-1">
              <p className="font-medium text-blue-800">AI正在分析中...</p>
              <p className="text-sm text-blue-600">{status?.message}</p>
              <div className="mt-2 h-2 bg-blue-200 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-blue-500 to-primary-500 transition-all duration-500"
                  style={{ width: `${(status?.progress || 0) * 100}%` }}
                />
              </div>
            </div>
          </div>
        </div>
      )}

      {isCompleted && meeting.analysis && (
        <>
          <div className="flex space-x-2 border-b border-gray-200">
            {[
              { id: 'overview', label: '总览', icon: Sparkles },
              { id: 'highlights', label: '亮点', icon: Lightbulb },
              { id: 'rhythm', label: '节奏', icon: Music },
              { id: 'characters', label: '角色', icon: Users },
              { id: 'training', label: '训练建议', icon: Gamepad2 },
              { id: 'laughter', label: '笑声标记', icon: Laugh },
              { id: 'report', label: '完整报告', icon: Download }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 px-4 py-2 border-b-2 transition-colors ${
                  activeTab === tab.id
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                <tab.icon className="w-4 h-4" />
                <span className="hidden sm:inline">{tab.label}</span>
              </button>
            ))}
          </div>

          <div className="min-h-[400px]">
            {activeTab === 'overview' && (
              <div className="space-y-6">
                <div className="bg-gradient-to-br from-primary-50 to-accent-50 rounded-xl p-6 border border-primary-100">
                  <h2 className="text-lg font-semibold text-gray-800 mb-3 flex items-center space-x-2">
                    <Sparkles className="w-5 h-5 text-primary-500" />
                    <span>演出总结</span>
                  </h2>
                  <p className="text-gray-700 leading-relaxed">{meeting.analysis.summary}</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-white rounded-xl p-5 border border-gray-100 shadow-sm">
                    <div className="text-3xl font-bold text-primary-600">
                      {meeting.laughter_marks?.length || 0}
                    </div>
                    <div className="text-sm text-gray-500">观众笑声次数</div>
                  </div>
                  <div className="bg-white rounded-xl p-5 border border-gray-100 shadow-sm">
                    <div className="text-3xl font-bold text-accent-600">
                      {meeting.analysis.highlights?.length || 0}
                    </div>
                    <div className="text-sm text-gray-500">表演亮点</div>
                  </div>
                  <div className="bg-white rounded-xl p-5 border border-gray-100 shadow-sm">
                    <div className="text-3xl font-bold text-green-600">
                      {meeting.analysis.training_recommendations?.length || 0}
                    </div>
                    <div className="text-sm text-gray-500">训练建议</div>
                  </div>
                </div>

                <div className="bg-white rounded-xl p-6 border border-gray-100 shadow-sm">
                  <h3 className="text-lg font-semibold text-gray-800 mb-4">🎯 关键洞察</h3>
                  <ul className="space-y-2">
                    {meeting.analysis.key_insights?.map((insight, i) => (
                      <li key={i} className="flex items-start space-x-3">
                        <span className="flex-shrink-0 w-6 h-6 rounded-full bg-primary-100 text-primary-600 flex items-center justify-center text-sm font-medium">
                          {i + 1}
                        </span>
                        <span className="text-gray-700">{insight}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="flex justify-center">
                  <button
                    onClick={handleRegenerate}
                    className="flex items-center space-x-2 px-6 py-3 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors text-gray-600"
                  >
                    <RefreshCw className="w-4 h-4" />
                    <span>重新生成分析</span>
                  </button>
                </div>
              </div>
            )}

            {activeTab === 'highlights' && (
              <div className="space-y-4">
                {meeting.analysis.highlights?.map((highlight, i) => (
                  <div key={i} className="bg-white rounded-xl p-5 border border-gray-100 shadow-sm hover:border-primary-200 transition-colors">
                    <div className="flex items-start justify-between">
                      <div className="flex items-center space-x-3">
                        <span className="text-2xl">
                          {highlight.type === 'acceptance' && '🤝'}
                          {highlight.type === 'harmony' && '🎯'}
                          {highlight.type === 'creativity' && '💡'}
                          {highlight.type === 'comedy' && '😂'}
                          {highlight.type === 'emotion' && '❤️'}
                        </span>
                        <div>
                          <p className="font-medium text-gray-800">{highlight.description}</p>
                          <div className="flex items-center space-x-4 mt-1 text-sm text-gray-500">
                            <span>⏱️ {formatTime(highlight.timestamp)}</span>
                            <span className={`px-2 py-0.5 rounded-full text-xs ${
                              highlight.impact === 'high' ? 'bg-green-100 text-green-700' :
                              highlight.impact === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                              'bg-gray-100 text-gray-700'
                            }`}>
                              {highlight.impact === 'high' ? '高影响' :
                               highlight.impact === 'medium' ? '中影响' : '低影响'}
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'rhythm' && (
              <div className="space-y-6">
                <div className="bg-white rounded-xl p-6 border border-gray-100 shadow-sm">
                  <h3 className="text-lg font-semibold text-gray-800 mb-4">🎵 节奏分析</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <p className="text-sm text-gray-500 mb-1">整体节奏</p>
                      <p className="text-2xl font-bold text-gray-800">
                        {meeting.analysis.rhythm_analysis.overall_pace === 'fast' && '⚡ 快速'}
                        {meeting.analysis.rhythm_analysis.overall_pace === 'moderate' && '🚶 中等'}
                        {meeting.analysis.rhythm_analysis.overall_pace === 'slow' && '🐢 缓慢'}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500 mb-1">平均响应时间</p>
                      <p className="text-2xl font-bold text-gray-800">
                        {meeting.analysis.rhythm_analysis.avg_response_time?.toFixed(2)} 秒
                      </p>
                    </div>
                  </div>
                </div>

                {meeting.analysis.rhythm_analysis.energy_curve?.length > 0 && (
                  <div className="bg-white rounded-xl p-6 border border-gray-100 shadow-sm">
                    <h3 className="text-lg font-semibold text-gray-800 mb-4">📊 能量曲线</h3>
                    <div className="flex items-end space-x-2 h-40">
                      {meeting.analysis.rhythm_analysis.energy_curve.map((energy, i) => (
                        <div key={i} className="flex-1 flex flex-col items-center">
                          <div
                            className="w-full bg-gradient-to-t from-primary-500 to-accent-500 rounded-t transition-all hover:opacity-80"
                            style={{ height: `${energy * 100}%`, minHeight: '4px' }}
                          />
                          <span className="text-xs text-gray-400 mt-2">{i + 1}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {meeting.analysis.rhythm_analysis.suggestions?.length > 0 && (
                  <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-6">
                    <h3 className="text-lg font-semibold text-yellow-800 mb-3">💭 节奏改进建议</h3>
                    <ul className="space-y-2">
                      {meeting.analysis.rhythm_analysis.suggestions.map((suggestion, i) => (
                        <li key={i} className="flex items-start space-x-2 text-yellow-700">
                          <span className="text-yellow-500">•</span>
                          <span>{suggestion}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {activeTab === 'characters' && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {meeting.analysis.character_relations?.map((relation, i) => (
                  <div key={i} className="bg-white rounded-xl p-5 border border-gray-100 shadow-sm">
                    <div className="flex items-center justify-between mb-3">
                      <h4 className="font-semibold text-gray-800">
                        {relation.character1} ↔ {relation.character2}
                      </h4>
                      <span className="px-2 py-1 bg-primary-100 text-primary-700 rounded-full text-xs">
                        {relation.relation_type}
                      </span>
                    </div>
                    <div className="mb-3">
                      <div className="flex justify-between text-sm text-gray-500 mb-1">
                        <span>关系强度</span>
                        <span>{(relation.strength * 100).toFixed(0)}%</span>
                      </div>
                      <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-primary-400 to-accent-500"
                          style={{ width: `${relation.strength * 100}%` }}
                        />
                      </div>
                    </div>
                    {relation.description && (
                      <p className="text-sm text-gray-600">{relation.description}</p>
                    )}
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'training' && (
              <div className="space-y-4">
                {meeting.analysis.training_recommendations?.map((game, i) => (
                  <div key={i} className="bg-white rounded-xl p-6 border border-gray-100 shadow-sm">
                    <div className="flex items-start justify-between mb-3">
                      <div>
                        <h4 className="text-lg font-semibold text-gray-800">🎲 {game.name}</h4>
                        <p className="text-sm text-gray-500">{game.purpose}</p>
                      </div>
                      <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm">
                        {game.duration}
                      </span>
                    </div>
                    <div className="space-y-2">
                      <div>
                        <p className="text-sm font-medium text-gray-700 mb-1">玩法说明</p>
                        <p className="text-sm text-gray-600">{game.instructions}</p>
                      </div>
                      <div className="bg-primary-50 rounded-lg p-3">
                        <p className="text-sm text-primary-700">
                          <span className="font-medium">推荐理由：</span>
                          {game.why_recommended}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'laughter' && (
              <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
                <table className="w-full">
                  <thead className="bg-gradient-to-r from-primary-500 to-accent-500 text-white">
                    <tr>
                      <th className="px-6 py-3 text-left text-sm font-medium">时间</th>
                      <th className="px-6 py-3 text-left text-sm font-medium">时长</th>
                      <th className="px-6 py-3 text-left text-sm font-medium">强度</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {meeting.laughter_marks?.map((lm, i) => (
                      <tr key={i} className="hover:bg-gray-50">
                        <td className="px-6 py-3 text-sm text-gray-700">
                          {formatTime(lm.start_time)} - {formatTime(lm.end_time)}
                        </td>
                        <td className="px-6 py-3 text-sm text-gray-600">
                          {(lm.end_time - lm.start_time).toFixed(1)} 秒
                        </td>
                        <td className="px-6 py-3">
                          <div className="flex items-center space-x-2">
                            <div className="w-24 h-2 bg-gray-200 rounded-full overflow-hidden">
                              <div
                                className="h-full bg-gradient-to-r from-pink-400 to-red-500"
                                style={{ width: `${lm.intensity * 100}%` }}
                              />
                            </div>
                            <span className="text-sm text-gray-600">{(lm.intensity * 100).toFixed(0)}%</span>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {activeTab === 'report' && (
              <div className="bg-white rounded-xl p-8 border border-gray-100 shadow-sm">
                <div className="markdown-body prose max-w-none">
                  <ReactMarkdown
                    remarkPlugins={[remarkGfm]}
                    rehypePlugins={[rehypeRaw]}
                  >
                    {meeting.markdown_report || ''}
                  </ReactMarkdown>
                </div>
              </div>
            )}
          </div>
        </>
      )}

      {showEmailModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6 space-y-6">
            <div className="text-center">
              <div className="w-16 h-16 mx-auto rounded-full bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center mb-4">
                <Mail className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-gray-800">发送复盘纪要</h3>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  收件人（多个邮箱用逗号分隔）
                </label>
                <input
                  type="text"
                  value={emailTo}
                  onChange={(e) => setEmailTo(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                  placeholder="actor1@example.com, actor2@example.com"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  邮件主题
                </label>
                <input
                  type="text"
                  value={emailSubject}
                  onChange={(e) => setEmailSubject(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                />
              </div>
            </div>

            <div className="flex space-x-3">
              <button
                onClick={() => setShowEmailModal(false)}
                className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
                disabled={emailSending}
              >
                取消
              </button>
              <button
                onClick={handleSendEmail}
                disabled={emailSending}
                className="flex-1 px-4 py-2 bg-gradient-to-r from-primary-500 to-accent-500 text-white rounded-lg hover:from-primary-600 hover:to-accent-600 transition-all font-medium disabled:opacity-50"
              >
                {emailSending ? '发送中...' : '发送邮件'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
