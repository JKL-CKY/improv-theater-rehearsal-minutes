import React, { useState, useRef, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft, Play, Pause, Volume2, VolumeX,
  Laugh, Trash2, Plus, SkipBack, SkipForward,
  AlertCircle
} from 'lucide-react';
import { getMeeting, addLaughterMark, deleteLaughterMark } from '../services/api';

export default function VideoPlayer() {
  const { id } = useParams();
  const navigate = useNavigate();
  const videoRef = useRef(null);
  const [meeting, setMeeting] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(1);
  const [isMuted, setIsMuted] = useState(false);
  const [laughters, setLaughters] = useState([]);
  const [showAddModal, setShowAddModal] = useState(false);
  const [newLaughter, setNewLaughter] = useState({
    start_time: 0,
    end_time: 0,
    intensity: 0.5
  });

  useEffect(() => {
    loadMeeting();
  }, [id]);

  const loadMeeting = async () => {
    try {
      const response = await getMeeting(id);
      setMeeting(response.data);
      setLaughters(response.data.laughter_marks || []);
    } catch (error) {
      console.error('Failed to load meeting:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const togglePlay = () => {
    if (videoRef.current) {
      if (isPlaying) {
        videoRef.current.pause();
      } else {
        videoRef.current.play();
      }
      setIsPlaying(!isPlaying);
    }
  };

  const handleTimeUpdate = () => {
    if (videoRef.current) {
      setCurrentTime(videoRef.current.currentTime);
    }
  };

  const handleLoadedMetadata = () => {
    if (videoRef.current) {
      setDuration(videoRef.current.duration);
    }
  };

  const handleSeek = (e) => {
    const time = parseFloat(e.target.value);
    if (videoRef.current) {
      videoRef.current.currentTime = time;
      setCurrentTime(time);
    }
  };

  const handleVolumeChange = (e) => {
    const vol = parseFloat(e.target.value);
    setVolume(vol);
    if (videoRef.current) {
      videoRef.current.volume = vol;
    }
    if (vol > 0) {
      setIsMuted(false);
    }
  };

  const toggleMute = () => {
    if (videoRef.current) {
      videoRef.current.muted = !isMuted;
      setIsMuted(!isMuted);
    }
  };

  const skip = (seconds) => {
    if (videoRef.current) {
      videoRef.current.currentTime = Math.max(0, Math.min(duration, currentTime + seconds));
    }
  };

  const handleAddLaughter = async () => {
    if (newLaughter.start_time >= newLaughter.end_time) {
      alert('结束时间必须大于开始时间');
      return;
    }

    try {
      await addLaughterMark(id, newLaughter);
      await loadMeeting();
      setShowAddModal(false);
      setNewLaughter({ start_time: 0, end_time: 0, intensity: 0.5 });
    } catch (error) {
      console.error('Failed to add laughter mark:', error);
      alert('添加失败，请重试');
    }
  };

  const handleDeleteLaughter = async (laughterId) => {
    if (window.confirm('确定要删除这个笑声标记吗？')) {
      try {
        await deleteLaughterMark(id, laughterId);
        await loadMeeting();
      } catch (error) {
        console.error('Failed to delete laughter mark:', error);
        alert('删除失败，请重试');
      }
    }
  };

  const markCurrentTimeAsStart = () => {
    setNewLaughter(prev => ({ ...prev, start_time: currentTime }));
  };

  const markCurrentTimeAsEnd = () => {
    setNewLaughter(prev => ({ ...prev, end_time: currentTime }));
  };

  const jumpToLaughter = (startTime) => {
    if (videoRef.current) {
      videoRef.current.currentTime = startTime;
      if (!isPlaying) {
        videoRef.current.play();
        setIsPlaying(true);
      }
    }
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

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate(`/meeting/${id}`)}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-800">{meeting.title}</h1>
            <p className="text-sm text-gray-500">视频回放与笑声标记</p>
          </div>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-primary-500 to-accent-500 text-white rounded-lg hover:from-primary-600 hover:to-accent-600 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>标记笑声</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-black rounded-2xl overflow-hidden shadow-xl">
            {meeting.video_url ? (
              <div className="video-container">
                <video
                  ref={videoRef}
                  onTimeUpdate={handleTimeUpdate}
                  onLoadedMetadata={handleLoadedMetadata}
                  onEnded={() => setIsPlaying(false)}
                  className="w-full"
                >
                  <source src={`/uploads/${meeting.video_url.split('/').pop()}`} type="video/mp4" />
                  您的浏览器不支持视频播放
                </video>
              </div>
            ) : (
              <div className="aspect-video flex items-center justify-center bg-gray-900">
                <div className="text-center text-gray-400">
                  <Play className="w-16 h-16 mx-auto mb-4 opacity-50" />
                  <p>暂无视频文件</p>
                  <p className="text-sm mt-2">请上传视频文件后再进行回放</p>
                </div>
              </div>
            )}
          </div>

          <div className="bg-white rounded-xl p-4 border border-gray-100 shadow-sm">
            <div className="relative mb-4">
              <input
                type="range"
                min="0"
                max={duration || 100}
                value={currentTime}
                onChange={handleSeek}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-primary-500"
              />
              {laughters.map((laughter) => (
                <div
                  key={laughter.id}
                  className="absolute top-0 h-2 bg-pink-400 opacity-50 rounded cursor-pointer hover:opacity-80 transition-opacity"
                  style={{
                    left: `${(laughter.start_time / (duration || 100)) * 100}%`,
                    width: `${((laughter.end_time - laughter.start_time) / (duration || 100)) * 100}%`
                  }}
                  onClick={() => jumpToLaughter(laughter.start_time)}
                  title={`笑声: ${formatTime(laughter.start_time)} - ${formatTime(laughter.end_time)}`}
                />
              ))}
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => skip(-10)}
                  className="p-2 hover:bg-gray-100 rounded-full transition-colors"
                >
                  <SkipBack className="w-5 h-5 text-gray-600" />
                </button>
                <button
                  onClick={togglePlay}
                  className="w-12 h-12 rounded-full bg-gradient-to-r from-primary-500 to-accent-500 text-white flex items-center justify-center hover:from-primary-600 hover:to-accent-600 transition-all shadow-lg"
                >
                  {isPlaying ? <Pause className="w-6 h-6" /> : <Play className="w-6 h-6 ml-1" />}
                </button>
                <button
                  onClick={() => skip(10)}
                  className="p-2 hover:bg-gray-100 rounded-full transition-colors"
                >
                  <SkipForward className="w-5 h-5 text-gray-600" />
                </button>
                <span className="text-sm text-gray-600 font-mono">
                  {formatTime(currentTime)} / {formatTime(duration)}
                </span>
              </div>

              <div className="flex items-center space-x-2">
                <button
                  onClick={toggleMute}
                  className="p-2 hover:bg-gray-100 rounded-full transition-colors"
                >
                  {isMuted ? (
                    <VolumeX className="w-5 h-5 text-gray-600" />
                  ) : (
                    <Volume2 className="w-5 h-5 text-gray-600" />
                  )}
                </button>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={isMuted ? 0 : volume}
                  onChange={handleVolumeChange}
                  className="w-24 h-1 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-primary-500"
                />
              </div>
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
            <div className="p-4 border-b border-gray-100">
              <h2 className="font-semibold text-gray-800 flex items-center space-x-2">
                <Laugh className="w-5 h-5 text-pink-500" />
                <span>笑声标记 ({laughters.length})</span>
              </h2>
            </div>
            <div className="max-h-[500px] overflow-y-auto">
              {laughters.length === 0 ? (
                <div className="p-8 text-center text-gray-400">
                  <Laugh className="w-12 h-12 mx-auto mb-3 opacity-50" />
                  <p>暂无笑声标记</p>
                  <p className="text-sm mt-1">点击"标记笑声"按钮添加</p>
                </div>
              ) : (
                <div className="divide-y divide-gray-50">
                  {laughters.map((laughter, index) => (
                    <div
                      key={laughter.id}
                      className="p-4 hover:bg-pink-50 transition-colors cursor-pointer group"
                      onClick={() => jumpToLaughter(laughter.start_time)}
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <div className="font-medium text-gray-800">
                            笑声 #{index + 1}
                          </div>
                          <div className="text-sm text-gray-500">
                            {formatTime(laughter.start_time)} - {formatTime(laughter.end_time)}
                          </div>
                        </div>
                        <div className="flex items-center space-x-2">
                          <div className="w-20 h-2 bg-gray-200 rounded-full overflow-hidden">
                            <div
                              className="h-full bg-gradient-to-r from-pink-400 to-red-500"
                              style={{ width: `${laughter.intensity * 100}%` }}
                            />
                          </div>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              handleDeleteLaughter(laughter.id);
                            }}
                            className="p-1 text-gray-400 hover:text-red-500 opacity-0 group-hover:opacity-100 transition-opacity"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="bg-primary-50 rounded-xl p-4 border border-primary-100">
            <h3 className="font-medium text-primary-800 mb-2">💡 操作提示</h3>
            <ul className="text-sm text-primary-700 space-y-1">
              <li>• 点击进度条上的粉色区域可以跳转到笑声位置</li>
              <li>• 使用 ±10秒 按钮快速定位</li>
              <li>• 在视频播放时可以实时标记笑声</li>
              <li>• 所有标记会同步到复盘报告中</li>
            </ul>
          </div>
        </div>
      </div>

      {showAddModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6 space-y-6">
            <div className="text-center">
              <div className="w-16 h-16 mx-auto rounded-full bg-gradient-to-br from-pink-500 to-red-500 flex items-center justify-center mb-4">
                <Laugh className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-gray-800">标记观众笑声</h3>
              <p className="text-sm text-gray-500 mt-1">
                当前播放时间: <span className="font-mono font-medium">{formatTime(currentTime)}</span>
              </p>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    开始时间 (秒)
                  </label>
                  <div className="flex space-x-2">
                    <input
                      type="number"
                      value={newLaughter.start_time}
                      onChange={(e) => setNewLaughter(prev => ({ ...prev, start_time: parseFloat(e.target.value) || 0 }))}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                      step="0.1"
                      min="0"
                    />
                    <button
                      onClick={markCurrentTimeAsStart}
                      className="px-3 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors text-sm"
                    >
                      当前
                    </button>
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    结束时间 (秒)
                  </label>
                  <div className="flex space-x-2">
                    <input
                      type="number"
                      value={newLaughter.end_time}
                      onChange={(e) => setNewLaughter(prev => ({ ...prev, end_time: parseFloat(e.target.value) || 0 }))}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                      step="0.1"
                      min="0"
                    />
                    <button
                      onClick={markCurrentTimeAsEnd}
                      className="px-3 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors text-sm"
                    >
                      当前
                    </button>
                  </div>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  笑声强度: {(newLaughter.intensity * 100).toFixed(0)}%
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={newLaughter.intensity}
                  onChange={(e) => setNewLaughter(prev => ({ ...prev, intensity: parseFloat(e.target.value) }))}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-pink-500"
                />
                <div className="flex justify-between text-xs text-gray-400 mt-1">
                  <span>轻微</span>
                  <span>中等</span>
                  <span>热烈</span>
                </div>
              </div>
            </div>

            <div className="flex space-x-3">
              <button
                onClick={() => setShowAddModal(false)}
                className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
              >
                取消
              </button>
              <button
                onClick={handleAddLaughter}
                className="flex-1 px-4 py-2 bg-gradient-to-r from-pink-500 to-red-500 text-white rounded-lg hover:from-pink-600 hover:to-red-600 transition-all font-medium"
              >
                添加标记
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
