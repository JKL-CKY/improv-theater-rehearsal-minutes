import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, FileVideo, FileAudio, Clock, CheckCircle, AlertCircle, Play, Sparkles } from 'lucide-react';
import { uploadVideo, uploadAudio, listMeetings, processMeeting } from '../services/api';

export default function Home() {
  const navigate = useNavigate();
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [meetings, setMeetings] = useState([]);
  const [title, setTitle] = useState('');
  const [participants, setParticipants] = useState('');
  const [directorName, setDirectorName] = useState('');
  const [showProcessModal, setShowProcessModal] = useState(false);
  const [pendingMeetingId, setPendingMeetingId] = useState(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    loadMeetings();
  }, []);

  const loadMeetings = async () => {
    try {
      const response = await listMeetings();
      setMeetings(response.data.meetings || []);
    } catch (error) {
      console.error('Failed to load meetings:', error);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      await handleFileUpload(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = async (e) => {
    if (e.target.files && e.target.files[0]) {
      await handleFileUpload(e.target.files[0]);
    }
  };

  const handleFileUpload = async (file) => {
    if (!file) return;

    const isVideo = file.type.startsWith('video/');
    const isAudio = file.type.startsWith('audio/');

    if (!isVideo && !isAudio) {
      alert('请上传视频或音频文件');
      return;
    }

    setUploading(true);
    setUploadProgress(0);

    try {
      const response = isVideo
        ? await uploadVideo(file, setUploadProgress)
        : await uploadAudio(file, setUploadProgress);

      setPendingMeetingId(response.data.meeting_id);
      setTitle(file.name);
      setShowProcessModal(true);
    } catch (error) {
      console.error('Upload failed:', error);
      alert('上传失败，请重试');
    } finally {
      setUploading(false);
    }
  };

  const handleStartProcess = async () => {
    if (!pendingMeetingId) return;

    try {
      const participantsList = participants
        .split(',')
        .map(p => p.trim())
        .filter(p => p);

      await processMeeting(pendingMeetingId, {
        video_path: '',
        title: title,
        participants: participantsList,
        director_name: directorName || undefined
      });

      setShowProcessModal(false);
      navigate(`/meeting/${pendingMeetingId}`);
    } catch (error) {
      console.error('Process failed:', error);
      alert('开始处理失败，请重试');
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'processing':
        return <Clock className="w-5 h-5 text-blue-500 animate-spin" />;
      case 'failed':
        return <AlertCircle className="w-5 h-5 text-red-500" />;
      default:
        return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusText = (status) => {
    switch (status) {
      case 'completed':
        return '已完成';
      case 'processing':
        return '处理中';
      case 'failed':
        return '处理失败';
      default:
        return '待处理';
    }
  };

  return (
    <div className="space-y-8">
      <div className="text-center mb-12">
        <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-gradient-to-br from-primary-500 to-accent-500 mb-6 animate-float">
          <Sparkles className="w-10 h-10 text-white" />
        </div>
        <h1 className="text-4xl font-bold text-gray-800 mb-4">
          "是的，而且" <span className="bg-gradient-to-r from-primary-600 to-accent-600 bg-clip-text text-transparent">即兴戏剧复盘</span>
        </h1>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto">
          上传演出视频，AI自动分析节奏、角色关系和表演亮点，生成轻松有趣的复盘纪要
        </p>
      </div>

      <div
        className={`relative border-2 border-dashed rounded-2xl p-12 text-center transition-all cursor-pointer ${
          dragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 bg-white hover:border-primary-400 hover:bg-gray-50'
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept="video/*,audio/*"
          onChange={handleFileSelect}
          className="hidden"
        />
        
        {uploading ? (
          <div className="space-y-4">
            <div className="w-16 h-16 mx-auto rounded-full bg-primary-100 flex items-center justify-center">
              <Upload className="w-8 h-8 text-primary-600 animate-bounce" />
            </div>
            <div className="max-w-md mx-auto">
              <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-primary-500 to-accent-500 transition-all duration-300"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
              <p className="mt-2 text-sm text-gray-600">上传中... {uploadProgress}%</p>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="flex justify-center space-x-4">
              <div className="w-16 h-16 rounded-full bg-primary-100 flex items-center justify-center">
                <FileVideo className="w-8 h-8 text-primary-600" />
              </div>
              <div className="w-16 h-16 rounded-full bg-accent-100 flex items-center justify-center">
                <FileAudio className="w-8 h-8 text-accent-600" />
              </div>
            </div>
            <div>
              <p className="text-lg font-medium text-gray-800">
                拖拽视频或音频文件到这里
              </p>
              <p className="text-sm text-gray-500 mt-1">
                或者点击选择文件
              </p>
            </div>
            <p className="text-xs text-gray-400">
              支持 MP4, MOV, MP3, WAV 等格式
            </p>
          </div>
        )}
      </div>

      {meetings.length > 0 && (
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">历史复盘</h2>
          <div className="space-y-3">
            {meetings.map((meeting) => (
              <div
                key={meeting.id}
                className="flex items-center justify-between p-4 rounded-xl border border-gray-100 hover:border-primary-200 hover:bg-primary-50/50 transition-all cursor-pointer group"
                onClick={() => navigate(`/meeting/${meeting.id}`)}
              >
                <div className="flex items-center space-x-4">
                  {getStatusIcon(meeting.status)}
                  <div>
                    <p className="font-medium text-gray-800 group-hover:text-primary-700 transition-colors">
                      {meeting.title}
                    </p>
                    <p className="text-sm text-gray-500">
                      {new Date(meeting.date).toLocaleString('zh-CN')}
                    </p>
                  </div>
                </div>
                <div className="flex items-center space-x-3">
                  <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                    meeting.status === 'completed'
                      ? 'bg-green-100 text-green-700'
                      : meeting.status === 'processing'
                      ? 'bg-blue-100 text-blue-700'
                      : meeting.status === 'failed'
                      ? 'bg-red-100 text-red-700'
                      : 'bg-gray-100 text-gray-700'
                  }`}>
                    {getStatusText(meeting.status)}
                  </span>
                  {meeting.status === 'completed' && (
                    <Play className="w-5 h-5 text-primary-500 opacity-0 group-hover:opacity-100 transition-opacity" />
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {showProcessModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6 space-y-6">
            <div className="text-center">
              <div className="w-16 h-16 mx-auto rounded-full bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center mb-4">
                <Sparkles className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-gray-800">开始AI分析</h3>
              <p className="text-sm text-gray-500 mt-1">
                填写以下信息，让AI更好地理解你的演出
              </p>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  演出名称
                </label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                  placeholder="例如：周六开放麦演出"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  参与演员（用逗号分隔）
                </label>
                <input
                  type="text"
                  value={participants}
                  onChange={(e) => setParticipants(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                  placeholder="例如：小明, 小红, 老王"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  导演姓名（可选）
                </label>
                <input
                  type="text"
                  value={directorName}
                  onChange={(e) => setDirectorName(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                  placeholder="例如：李导"
                />
              </div>
            </div>

            <div className="flex space-x-3">
              <button
                onClick={() => setShowProcessModal(false)}
                className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
              >
                取消
              </button>
              <button
                onClick={handleStartProcess}
                className="flex-1 px-4 py-2 bg-gradient-to-r from-primary-500 to-accent-500 text-white rounded-lg hover:from-primary-600 hover:to-accent-600 transition-all font-medium"
              >
                开始分析
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
