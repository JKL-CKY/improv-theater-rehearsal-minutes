import os
import uuid
import logging
import shutil
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import aiofiles

from dotenv import load_dotenv
load_dotenv()

from .models import (
    MeetingRecord, MeetingAnalysis, LaughterMark,
    EmailRequest, ProcessVideoRequest, SpeakerRole
)
from .audio_processor import AudioProcessor
from .analyzer import ImprovisationAnalyzer
from .markdown_generator import MarkdownGenerator
from .email_sender import EmailSender

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="即兴戏剧复盘系统 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

audio_processor = AudioProcessor()
analyzer = ImprovisationAnalyzer()
email_sender = EmailSender()

meeting_records: Dict[str, MeetingRecord] = {}


class ProcessStatus(BaseModel):
    meeting_id: str
    status: str
    progress: float = 0.0
    message: str = ""


processing_status: Dict[str, ProcessStatus] = {}


@app.get("/")
async def root():
    return {"message": "欢迎使用即兴戏剧复盘系统 API", "version": "1.0.0"}


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/api/upload/video")
async def upload_video(file: UploadFile = File(...)):
    try:
        meeting_id = str(uuid.uuid4())
        file_ext = os.path.splitext(file.filename)[1]
        video_path = os.path.join(UPLOAD_DIR, f"{meeting_id}{file_ext}")
        
        async with aiofiles.open(video_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
        
        meeting_record = MeetingRecord(
            id=meeting_id,
            title=file.filename,
            date=datetime.now(),
            video_url=video_path,
            participants=[]
        )
        meeting_records[meeting_id] = meeting_record
        
        return {
            "meeting_id": meeting_id,
            "filename": file.filename,
            "video_path": video_path
        }
    except Exception as e:
        logger.error(f"Error uploading video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload/audio")
async def upload_audio(file: UploadFile = File(...)):
    try:
        meeting_id = str(uuid.uuid4())
        file_ext = os.path.splitext(file.filename)[1]
        audio_path = os.path.join(UPLOAD_DIR, f"{meeting_id}{file_ext}")
        
        async with aiofiles.open(audio_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
        
        meeting_record = MeetingRecord(
            id=meeting_id,
            title=file.filename,
            date=datetime.now(),
            audio_url=audio_path,
            participants=[]
        )
        meeting_records[meeting_id] = meeting_record
        
        return {
            "meeting_id": meeting_id,
            "filename": file.filename,
            "audio_path": audio_path
        }
    except Exception as e:
        logger.error(f"Error uploading audio: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/meetings/{meeting_id}/process")
async def process_meeting(
    meeting_id: str,
    request: ProcessVideoRequest,
    background_tasks: BackgroundTasks
):
    if meeting_id not in meeting_records:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    record = meeting_records[meeting_id]
    record.title = request.title
    record.participants = request.participants
    
    processing_status[meeting_id] = ProcessStatus(
        meeting_id=meeting_id,
        status="processing",
        progress=0.0,
        message="开始处理..."
    )
    
    background_tasks.add_task(
        process_meeting_background,
        meeting_id,
        request.director_name
    )
    
    return {
        "meeting_id": meeting_id,
        "status": "processing",
        "message": "处理已开始，请稍后查询状态"
    }


async def process_meeting_background(meeting_id: str, director_name: Optional[str] = None):
    try:
        record = meeting_records[meeting_id]
        status = processing_status[meeting_id]
        
        status.progress = 0.1
        status.message = "提取音频..."
        
        if record.video_url and os.path.exists(record.video_url):
            audio_path = audio_processor.extract_audio_from_video(record.video_url)
            record.audio_url = audio_path
        elif record.audio_url and os.path.exists(record.audio_url):
            audio_path = record.audio_url
        else:
            status.status = "failed"
            status.message = "找不到音频或视频文件"
            return
        
        status.progress = 0.3
        status.message = "检测观众笑声..."
        laughter_marks = audio_processor.detect_laughter(audio_path)
        record.laughter_marks = laughter_marks
        
        status.progress = 0.5
        status.message = "说话人分离..."
        speaker_segments = audio_processor.diarize_speakers(audio_path)
        speaker_segments = audio_processor.assign_roles(speaker_segments, director_name)
        record.speaker_segments = speaker_segments
        
        status.progress = 0.7
        status.message = "语音转写..."
        transcript_segments = audio_processor.transcribe_audio(audio_path)
        transcript_segments, speaker_segments = audio_processor.merge_transcript_with_speakers(
            transcript_segments, speaker_segments
        )
        record.transcript_segments = transcript_segments
        
        status.progress = 0.85
        status.message = "AI深度分析..."
        duration = 600.0
        if transcript_segments:
            duration = max(seg.end_time for seg in transcript_segments)
        
        analysis = analyzer.analyze_meeting(
            transcript_segments,
            laughter_marks,
            speaker_segments,
            duration
        )
        record.analysis = analysis
        
        status.progress = 0.95
        status.message = "生成复盘纪要..."
        markdown_report = MarkdownGenerator.generate_markdown(record)
        record.markdown_report = markdown_report
        
        markdown_path = os.path.join(OUTPUT_DIR, f"{meeting_id}_report.md")
        with open(markdown_path, 'w', encoding='utf-8') as f:
            f.write(markdown_report)
        
        html_path = os.path.join(OUTPUT_DIR, f"{meeting_id}_report.html")
        html_content = MarkdownGenerator.markdown_to_html(markdown_report)
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        status.progress = 1.0
        status.status = "completed"
        status.message = "处理完成！"
        
        logger.info(f"Meeting {meeting_id} processed successfully")
        
    except Exception as e:
        logger.error(f"Error processing meeting {meeting_id}: {e}")
        if meeting_id in processing_status:
            processing_status[meeting_id].status = "failed"
            processing_status[meeting_id].message = f"处理失败: {str(e)}"


@app.get("/api/meetings/{meeting_id}/status")
async def get_processing_status(meeting_id: str):
    if meeting_id not in processing_status:
        raise HTTPException(status_code=404, detail="Processing status not found")
    
    return processing_status[meeting_id]


@app.get("/api/meetings/{meeting_id}")
async def get_meeting(meeting_id: str):
    if meeting_id not in meeting_records:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    return meeting_records[meeting_id]


@app.get("/api/meetings")
async def list_meetings():
    return {
        "meetings": [
            {
                "id": record.id,
                "title": record.title,
                "date": record.date.isoformat(),
                "status": processing_status.get(record.id, {}).status if record.id in processing_status else "pending",
                "has_analysis": record.analysis is not None
            }
            for record in meeting_records.values()
        ]
    }


@app.get("/api/meetings/{meeting_id}/download/markdown")
async def download_markdown(meeting_id: str):
    if meeting_id not in meeting_records:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    record = meeting_records[meeting_id]
    if not record.markdown_report:
        raise HTTPException(status_code=404, detail="Markdown report not found")
    
    markdown_path = os.path.join(OUTPUT_DIR, f"{meeting_id}_report.md")
    if not os.path.exists(markdown_path):
        with open(markdown_path, 'w', encoding='utf-8') as f:
            f.write(record.markdown_report)
    
    return FileResponse(
        markdown_path,
        media_type="text/markdown",
        filename=f"{record.title}_复盘纪要.md"
    )


@app.get("/api/meetings/{meeting_id}/download/html")
async def download_html(meeting_id: str):
    if meeting_id not in meeting_records:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    record = meeting_records[meeting_id]
    
    html_path = os.path.join(OUTPUT_DIR, f"{meeting_id}_report.html")
    if not os.path.exists(html_path):
        if not record.markdown_report:
            record.markdown_report = MarkdownGenerator.generate_markdown(record)
        html_content = MarkdownGenerator.markdown_to_html(record.markdown_report)
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    return FileResponse(
        html_path,
        media_type="text/html",
        filename=f"{record.title}_复盘纪要.html"
    )


@app.post("/api/meetings/{meeting_id}/send-email")
async def send_email(meeting_id: str, request: EmailRequest):
    if meeting_id not in meeting_records:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    record = meeting_records[meeting_id]
    if not record.markdown_report:
        raise HTTPException(status_code=400, detail="请先生成复盘纪要")
    
    html_content = MarkdownGenerator.markdown_to_html(record.markdown_report)
    
    success = email_sender.send_email(
        to_emails=request.to_emails,
        subject=request.subject,
        markdown_content=record.markdown_report,
        html_content=html_content,
        cc_emails=request.cc_emails
    )
    
    if success:
        return {"status": "success", "message": "邮件发送成功"}
    else:
        return {"status": "warning", "message": "邮件未发送（可能缺少SMTP配置），但纪要已生成"}


@app.post("/api/meetings/{meeting_id}/laughter")
async def add_laughter_mark(meeting_id: str, laughter: LaughterMark):
    if meeting_id not in meeting_records:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    record = meeting_records[meeting_id]
    laughter.id = str(uuid.uuid4())
    laughter.timestamp = datetime.now()
    record.laughter_marks.append(laughter)
    
    return {"status": "success", "laughter_id": laughter.id}


@app.delete("/api/meetings/{meeting_id}/laughter/{laughter_id}")
async def delete_laughter_mark(meeting_id: str, laughter_id: str):
    if meeting_id not in meeting_records:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    record = meeting_records[meeting_id]
    record.laughter_marks = [
        lm for lm in record.laughter_marks if lm.id != laughter_id
    ]
    
    return {"status": "success"}


@app.put("/api/meetings/{meeting_id}/regenerate")
async def regenerate_analysis(meeting_id: str):
    if meeting_id not in meeting_records:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    record = meeting_records[meeting_id]
    
    if not record.transcript_segments:
        raise HTTPException(status_code=400, detail="请先完成语音转写")
    
    duration = 600.0
    if record.transcript_segments:
        duration = max(seg.end_time for seg in record.transcript_segments)
    
    analysis = analyzer.analyze_meeting(
        record.transcript_segments,
        record.laughter_marks,
        record.speaker_segments,
        duration
    )
    record.analysis = analysis
    
    markdown_report = MarkdownGenerator.generate_markdown(record)
    record.markdown_report = markdown_report
    
    return {"status": "success", "message": "分析已重新生成"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
