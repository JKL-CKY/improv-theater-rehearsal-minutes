# 🎭 "是的，而且" 即兴戏剧复盘系统

面向即兴戏剧剧团复盘会议的全栈应用，提供AI驱动的表演分析和纪要生成功能。

## ✨ 功能特性

### 🎬 前端功能
- **视频回放**: 上传并回放演出视频
- **笑声标记**: 手动或自动标记观众笑声位置和强度
- **实时互动**: 点击进度条快速跳转到笑声时刻
- **数据可视化**: 直观展示表演分析结果

### 🤖 后端AI能力
- **Pyannote说话人分离**: 自动区分演员与导演的发言
- **Whisper语音转写**: 高精度中文语音识别
- **OpenAI深度分析**:
  - 🎵 节奏分析（整体节奏、响应时间、能量曲线）
  - 👥 角色关系分析
  - ✨ 表演亮点提取
  - 🎮 训练游戏推荐
- **Markdown纪要生成**: 自动生成轻松活泼的复盘报告
- **邮件发送**: 一键发送纪要给所有参与者

## 🏗️ 技术栈

### 后端
- **框架**: FastAPI + Python 3.9+
- **AI模型**:
  - pyannote.audio (说话人分离)
  - OpenAI Whisper (语音转写)
  - GPT-4 (深度分析)
- **音频处理**: librosa, soundfile, moviepy
- **邮件服务**: aiosmtplib

### 前端
- **框架**: React 18 + Vite
- **样式**: Tailwind CSS
- **图标**: Lucide React
- **Markdown渲染**: react-markdown

## 📦 快速开始

### 环境配置

1. 复制环境变量模板：
```bash
cp .env.example .env
```

2. 填写必要的API密钥：
```env
HF_TOKEN=your_huggingface_token
OPENAI_API_KEY=your_openai_api_key
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
PYANNOTE_AUTH_TOKEN=your_pyannote_token
```

### 后端启动

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

或直接运行：
```bash
run_backend.bat
```

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

或直接运行：
```bash
run_frontend.bat
```

## 🚀 使用流程

1. **上传视频**: 在首页拖拽或点击上传演出视频
2. **填写信息**: 输入演出名称、参与演员、导演姓名
3. **AI分析**: 系统自动进行：
   - 音频提取
   - 观众笑声检测
   - 说话人分离与角色分配
   - 语音转写
   - AI深度分析
   - 生成Markdown纪要
4. **视频回放**: 在播放器中查看和编辑笑声标记
5. **查看报告**: 浏览节奏分析、亮点、角色关系等
6. **发送邮件**: 一键发送复盘纪要给所有参与者

## 📁 项目结构

```
auto112/
├── backend/                    # 后端代码
│   ├── __init__.py
│   ├── main.py                # FastAPI主应用
│   ├── models.py              # 数据模型
│   ├── audio_processor.py     # 音频处理模块
│   ├── analyzer.py            # AI分析模块
│   ├── markdown_generator.py  # Markdown生成器
│   └── email_sender.py        # 邮件发送模块
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── components/        # 公共组件
│   │   ├── pages/            # 页面组件
│   │   │   ├── Home.jsx
│   │   │   ├── MeetingDetail.jsx
│   │   │   └── VideoPlayer.jsx
│   │   ├── services/         # API服务
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
├── uploads/                   # 上传文件目录
├── outputs/                   # 输出文件目录
├── requirements.txt           # Python依赖
├── .env.example              # 环境变量模板
├── run_backend.bat           # 后端启动脚本
└── run_frontend.bat          # 前端启动脚本
```

## 🔧 API接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/upload/video` | 上传视频 |
| POST | `/api/upload/audio` | 上传音频 |
| POST | `/api/meetings/{id}/process` | 开始AI分析 |
| GET | `/api/meetings/{id}/status` | 查询处理状态 |
| GET | `/api/meetings/{id}` | 获取会议详情 |
| GET | `/api/meetings` | 获取会议列表 |
| GET | `/api/meetings/{id}/download/markdown` | 下载Markdown报告 |
| GET | `/api/meetings/{id}/download/html` | 下载HTML报告 |
| POST | `/api/meetings/{id}/send-email` | 发送邮件 |
| POST | `/api/meetings/{id}/laughter` | 添加笑声标记 |
| DELETE | `/api/meetings/{id}/laughter/{id}` | 删除笑声标记 |
| PUT | `/api/meetings/{id}/regenerate` | 重新生成分析 |

## 📧 邮件功能说明

系统支持通过SMTP发送复盘纪要邮件，包含：
- Markdown格式纯文本版本
- 精美HTML格式版本
- 支持多个收件人
- 支持抄送

## 🎯 训练游戏库

系统内置多种即兴戏剧训练游戏推荐，根据分析结果智能推荐：
- 是的而且接龙
- 情感过山车
- 默剧讲故事
- 场景接力
- 角色互换
- ... 更多

## 📝 License

MIT License
