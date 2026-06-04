from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class SpeakerRole(str, Enum):
    ACTOR = "actor"
    DIRECTOR = "director"
    AUDIENCE = "audience"
    UNKNOWN = "unknown"


class LaughterMark(BaseModel):
    id: str
    start_time: float
    end_time: float
    intensity: float = Field(ge=0.0, le=1.0)
    timestamp: Optional[datetime] = None


class SpeakerSegment(BaseModel):
    id: str
    speaker_id: str
    role: SpeakerRole = SpeakerRole.UNKNOWN
    start_time: float
    end_time: float
    text: str = ""
    confidence: float = 0.0


class TranscriptSegment(BaseModel):
    id: str
    start_time: float
    end_time: float
    text: str
    speaker_id: Optional[str] = None
    language: str = "zh"


class CharacterRelation(BaseModel):
    character1: str
    character2: str
    relation_type: str
    strength: float = Field(ge=0.0, le=1.0)
    description: str = ""


class RhythmAnalysis(BaseModel):
    overall_pace: str
    avg_response_time: float
    dead_air_segments: List[Dict[str, Any]] = []
    energy_curve: List[float] = []
    suggestions: List[str] = []


class PerformanceHighlight(BaseModel):
    id: str
    timestamp: float
    description: str
    type: str
    impact: str


class TrainingGame(BaseModel):
    name: str
    purpose: str
    duration: str
    instructions: str
    why_recommended: str


class MeetingAnalysis(BaseModel):
    summary: str
    highlights: List[PerformanceHighlight] = []
    rhythm_analysis: RhythmAnalysis
    character_relations: List[CharacterRelation] = []
    training_recommendations: List[TrainingGame] = []
    key_insights: List[str] = []


class MeetingRecord(BaseModel):
    id: str
    title: str
    date: datetime
    video_url: Optional[str] = None
    audio_url: Optional[str] = None
    laughter_marks: List[LaughterMark] = []
    speaker_segments: List[SpeakerSegment] = []
    transcript_segments: List[TranscriptSegment] = []
    analysis: Optional[MeetingAnalysis] = None
    markdown_report: Optional[str] = None
    participants: List[str] = []


class EmailRequest(BaseModel):
    to_emails: List[str]
    subject: str
    meeting_id: str
    cc_emails: Optional[List[str]] = None


class ProcessVideoRequest(BaseModel):
    video_path: str
    title: str
    participants: List[str] = []
    director_name: Optional[str] = None
