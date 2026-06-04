import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
});

export const uploadVideo = (file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);
  
  return api.post('/upload/video', formData, {
    onUploadProgress: (progressEvent) => {
      if (onProgress) {
        const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onProgress(percentCompleted);
      }
    }
  });
};

export const uploadAudio = (file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);
  
  return api.post('/upload/audio', formData, {
    onUploadProgress: (progressEvent) => {
      if (onProgress) {
        const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onProgress(percentCompleted);
      }
    }
  });
};

export const processMeeting = (meetingId, data) => {
  return api.post(`/meetings/${meetingId}/process`, data);
};

export const getProcessingStatus = (meetingId) => {
  return api.get(`/meetings/${meetingId}/status`);
};

export const getMeeting = (meetingId) => {
  return api.get(`/meetings/${meetingId}`);
};

export const listMeetings = () => {
  return api.get('/meetings');
};

export const downloadMarkdown = (meetingId) => {
  window.open(`/api/meetings/${meetingId}/download/markdown`, '_blank');
};

export const downloadHtml = (meetingId) => {
  window.open(`/api/meetings/${meetingId}/download/html`, '_blank');
};

export const sendEmail = (meetingId, data) => {
  return api.post(`/meetings/${meetingId}/send-email`, data);
};

export const addLaughterMark = (meetingId, laughter) => {
  return api.post(`/meetings/${meetingId}/laughter`, laughter);
};

export const deleteLaughterMark = (meetingId, laughterId) => {
  return api.delete(`/meetings/${meetingId}/laughter/${laughterId}`);
};

export const regenerateAnalysis = (meetingId) => {
  return api.put(`/meetings/${meetingId}/regenerate`);
};

export default api;
