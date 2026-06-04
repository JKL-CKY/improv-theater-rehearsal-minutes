import os
import logging
import uuid
import numpy as np
import librosa
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
from moviepy.editor import VideoFileClip

from .models import SpeakerSegment, SpeakerRole, LaughterMark, TranscriptSegment

logger = logging.getLogger(__name__)


class AudioProcessor:
    def __init__(self, hf_token: Optional[str] = None, pyannote_auth_token: Optional[str] = None):
        self.hf_token = hf_token or os.getenv("HF_TOKEN")
        self.pyannote_token = pyannote_auth_token or os.getenv("PYANNOTE_AUTH_TOKEN")
        self._pyannote_pipeline = None
        self._whisper_model = None

    def _get_pyannote_pipeline(self):
        if self._pyannote_pipeline is None:
            try:
                from pyannote.audio import Pipeline
                self._pyannote_pipeline = Pipeline.from_pretrained(
                    "pyannote/speaker-diarization-3.1",
                    use_auth_token=self.pyannote_token
                )
                logger.info("Pyannote pipeline loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load pyannote pipeline: {e}")
                self._pyannote_pipeline = None
        return self._pyannote_pipeline

    def _get_whisper_model(self):
        if self._whisper_model is None:
            try:
                import whisper
                self._whisper_model = whisper.load_model("base")
                logger.info("Whisper model loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load whisper model: {e}")
                self._whisper_model = None
        return self._whisper_model

    def extract_audio_from_video(self, video_path: str, output_dir: str = "temp_audio") -> str:
        os.makedirs(output_dir, exist_ok=True)
        audio_path = os.path.join(output_dir, f"{uuid.uuid4()}.wav")
        
        try:
            video = VideoFileClip(video_path)
            video.audio.write_audiofile(audio_path, codec='pcm_s16le')
            video.close()
            logger.info(f"Audio extracted to {audio_path}")
            return audio_path
        except Exception as e:
            logger.error(f"Error extracting audio: {e}")
            raise

    def detect_laughter(self, audio_path: str) -> List[LaughterMark]:
        laughter_marks = []
        
        try:
            y, sr = librosa.load(audio_path, sr=22050)
            duration = librosa.get_duration(y=y, sr=sr)
            
            energy = librosa.feature.rms(y=y)[0]
            times = librosa.times_like(energy, sr=sr)
            
            threshold = np.mean(energy) + 1.5 * np.std(energy)
            peaks = np.where(energy > threshold)[0]
            
            if len(peaks) > 0:
                current_peak = []
                for i, peak_idx in enumerate(peaks):
                    if i == 0 or peak_idx - peaks[i-1] <= 5:
                        current_peak.append(peak_idx)
                    else:
                        if len(current_peak) >= 3:
                            start_time = times[current_peak[0]]
                            end_time = times[current_peak[-1]]
                            intensity = float(np.mean(energy[current_peak]) / np.max(energy))
                            laughter_marks.append(LaughterMark(
                                id=str(uuid.uuid4()),
                                start_time=float(start_time),
                                end_time=float(end_time),
                                intensity=min(intensity, 1.0),
                                timestamp=datetime.now()
                            ))
                        current_peak = [peak_idx]
                
                if len(current_peak) >= 3:
                    start_time = times[current_peak[0]]
                    end_time = times[current_peak[-1]]
                    intensity = float(np.mean(energy[current_peak]) / np.max(energy))
                    laughter_marks.append(LaughterMark(
                        id=str(uuid.uuid4()),
                        start_time=float(start_time),
                        end_time=float(end_time),
                        intensity=min(intensity, 1.0),
                        timestamp=datetime.now()
                    ))
            
            logger.info(f"Detected {len(laughter_marks)} laughter segments")
        except Exception as e:
            logger.error(f"Error detecting laughter: {e}")
        
        return laughter_marks

    def diarize_speakers(self, audio_path: str) -> List[SpeakerSegment]:
        speaker_segments = []
        pipeline = self._get_pyannote_pipeline()
        
        if pipeline is None:
            logger.warning("Pyannote pipeline not available, returning empty segments")
            return speaker_segments
        
        try:
            diarization = pipeline(audio_path)
            
            for segment, _, speaker in diarization.itertracks(yield_label=True):
                speaker_segments.append(SpeakerSegment(
                    id=str(uuid.uuid4()),
                    speaker_id=str(speaker),
                    start_time=float(segment.start),
                    end_time=float(segment.end),
                    confidence=0.8,
                    role=SpeakerRole.UNKNOWN
                ))
            
            logger.info(f"Diarized {len(speaker_segments)} speaker segments")
        except Exception as e:
            logger.error(f"Error in speaker diarization: {e}")
        
        return speaker_segments

    def assign_roles(self, 
                     speaker_segments: List[SpeakerSegment], 
                     director_name: Optional[str] = None) -> List[SpeakerSegment]:
        speaker_stats: Dict[str, Dict[str, Any]] = {}
        
        for seg in speaker_segments:
            if seg.speaker_id not in speaker_stats:
                speaker_stats[seg.speaker_id] = {
                    "total_duration": 0.0,
                    "segment_count": 0,
                    "segments": []
                }
            duration = seg.end_time - seg.start_time
            speaker_stats[seg.speaker_id]["total_duration"] += duration
            speaker_stats[seg.speaker_id]["segment_count"] += 1
            speaker_stats[seg.speaker_id]["segments"].append(seg)
        
        if not speaker_stats:
            return speaker_segments
        
        sorted_speakers = sorted(
            speaker_stats.items(),
            key=lambda x: x[1]["total_duration"],
            reverse=True
        )
        
        if director_name and len(sorted_speakers) > 0:
            director_id = sorted_speakers[0][0]
            for seg in speaker_stats[director_id]["segments"]:
                seg.role = SpeakerRole.DIRECTOR
            if len(sorted_speakers) > 1:
                for speaker_id, _ in sorted_speakers[1:]:
                    for seg in speaker_stats[speaker_id]["segments"]:
                        seg.role = SpeakerRole.ACTOR
        else:
            if len(sorted_speakers) > 0:
                director_id = sorted_speakers[0][0]
                for seg in speaker_stats[director_id]["segments"]:
                    seg.role = SpeakerRole.DIRECTOR
            if len(sorted_speakers) > 1:
                for speaker_id, _ in sorted_speakers[1:]:
                    for seg in speaker_stats[speaker_id]["segments"]:
                        seg.role = SpeakerRole.ACTOR
        
        logger.info("Roles assigned to speakers")
        return speaker_segments

    def transcribe_audio(self, audio_path: str) -> List[TranscriptSegment]:
        transcript_segments = []
        model = self._get_whisper_model()
        
        if model is None:
            logger.warning("Whisper model not available, returning empty transcript")
            return transcript_segments
        
        try:
            result = model.transcribe(audio_path, language="zh", word_timestamps=True)
            
            for segment in result.get("segments", []):
                transcript_segments.append(TranscriptSegment(
                    id=str(uuid.uuid4()),
                    start_time=float(segment["start"]),
                    end_time=float(segment["end"]),
                    text=segment["text"].strip(),
                    language=segment.get("language", "zh")
                ))
            
            logger.info(f"Transcribed {len(transcript_segments)} segments")
        except Exception as e:
            logger.error(f"Error in transcription: {e}")
        
        return transcript_segments

    def merge_transcript_with_speakers(
        self,
        transcript_segments: List[TranscriptSegment],
        speaker_segments: List[SpeakerSegment]
    ) -> Tuple[List[TranscriptSegment], List[SpeakerSegment]]:
        for t_seg in transcript_segments:
            t_mid = (t_seg.start_time + t_seg.end_time) / 2
            
            best_match = None
            best_overlap = 0
            
            for s_seg in speaker_segments:
                overlap_start = max(t_seg.start_time, s_seg.start_time)
                overlap_end = min(t_seg.end_time, s_seg.end_time)
                overlap = max(0, overlap_end - overlap_start)
                
                if overlap > best_overlap:
                    best_overlap = overlap
                    best_match = s_seg
            
            if best_match and best_overlap > 0.3:
                t_seg.speaker_id = best_match.speaker_id
                if not best_match.text:
                    best_match.text = t_seg.text
                else:
                    best_match.text += " " + t_seg.text
        
        logger.info("Merged transcript with speaker segments")
        return transcript_segments, speaker_segments
