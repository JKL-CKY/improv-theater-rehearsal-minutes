import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Home from './pages/Home';
import MeetingDetail from './pages/MeetingDetail';
import VideoPlayer from './pages/VideoPlayer';

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/meeting/:id" element={<MeetingDetail />} />
        <Route path="/player/:id" element={<VideoPlayer />} />
      </Routes>
    </Layout>
  );
}

export default App;
