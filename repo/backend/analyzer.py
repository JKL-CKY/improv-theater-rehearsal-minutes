import os
import logging
import json
import uuid
from typing import List, Dict, Any, Optional
from openai import OpenAI

from .models import (
    MeetingAnalysis, PerformanceHighlight, RhythmAnalysis,
    CharacterRelation, TrainingGame, TranscriptSegment,
    SpeakerSegment, LaughterMark
)

logger = logging.getLogger(__name__)


class ImprovisationAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def _call_openai(self, system_prompt: str, user_prompt: str) -> str:
        if self.client is None:
            logger.warning("OpenAI client not configured, returning mock response")
            return self._get_mock_response(system_prompt)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._get_mock_response(system_prompt)

    def _get_mock_response(self, system_prompt: str) -> str:
        if "rhythm" in system_prompt.lower() or "节奏" in system_prompt:
            return json.dumps({
                "overall_pace": "moderate",
                "avg_response_time": 1.8,
                "dead_air_segments": [
                    {"start": 45.2, "end": 48.5, "duration": 3.3, "reason": "演员思考停顿"}
                ],
                "energy_curve": [0.6, 0.7, 0.8, 0.9, 0.7, 0.8, 0.9, 0.85],
                "suggestions": [
                    "在开场30秒内更快建立场景",
                    "减少长时间的思考停顿，用'是的而且'自然过渡"
                ]
            })
        elif "highlight" in system_prompt.lower() or "亮点" in system_prompt:
            return json.dumps({
                "highlights": [
                    {
                        "id": str(uuid.uuid4()),
                        "timestamp": 120.5,
                        "description": "演员A用'是的而且'完美承接了演员B的疯狂设定，将场景推向高潮",
                        "type": "acceptance",
                        "impact": "high"
                    },
                    {
                        "id": str(uuid.uuid4()),
                        "timestamp": 340.2,
                        "description": "两位演员在没有沟通的情况下同时想到了相同的梗，产生了神奇的默契时刻",
                        "type": "harmony",
                        "impact": "medium"
                    }
                ],
                "key_insights": [
                    "演员们对'是的而且'原则的运用越来越熟练",
                    "角色关系的建立比上次演出更加清晰",
                    "观众在第3分钟和第7分钟的笑声最密集，说明这两段的喜剧效果最好"
                ]
            })
        elif "character" in system_prompt.lower() or "角色" in system_prompt:
            return json.dumps({
                "character_relations": [
                    {
                        "character1": "小明",
                        "character2": "小红",
                        "relation_type": "恋人",
                        "strength": 0.85,
                        "description": "两人之间有着微妙的情感张力，对话中充满暗示"
                    },
                    {
                        "character1": "老王",
                        "character2": "小明",
                        "relation_type": "师徒",
                        "strength": 0.7,
                        "description": "老王总是在指导小明，但小明时常反叛"
                    }
                ]
            })
        elif "training" in system_prompt.lower() or "训练" in system_prompt:
            return json.dumps({
                "training_recommendations": [
                    {
                        "name": "是的而且接龙",
                        "purpose": "练习快速接受和发展创意",
                        "duration": "15分钟",
                        "instructions": "围成一圈，每人说一句话，必须以'是的而且'开头，承接上一个人的话",
                        "why_recommended": "观察到有几次演员犹豫了，这个游戏可以训练快速反应能力"
                    },
                    {
                        "name": "情感过山车",
                        "purpose": "练习在场景中快速转换情绪",
                        "duration": "20分钟",
                        "instructions": "两人一组表演场景，导演随机喊出情绪，演员必须立即融入当前情绪继续表演",
                        "why_recommended": "场景的情感变化较为平缓，需要更多的情感起伏来吸引观众"
                    },
                    {
                        "name": "默剧讲故事",
                        "purpose": "练习非语言表达和肢体默契",
                        "duration": "10分钟",
                        "instructions": "不用语言，只用肢体动作和表情来讲述一个完整的故事",
                        "why_recommended": "发现有些演员过度依赖台词，肢体表达可以增强表演的层次感"
                    }
                ]
            })
        else:
            return json.dumps({"summary": "这是一次精彩的即兴戏剧表演，演员们展现了良好的团队协作和创意能力。"})

    def analyze_rhythm(
        self,
        transcript_segments: List[TranscriptSegment],
        laughter_marks: List[LaughterMark],
        duration: float
    ) -> RhythmAnalysis:
        system_prompt = """
        你是一位专业的即兴戏剧导演和节奏分析师。请分析以下即兴戏剧表演的节奏：
        
        分析要点：
        1. 整体节奏（快/中/慢）
        2. 平均响应时间（演员之间的对话间隔）
        3. 冷场片段（超过2秒的停顿）
        4. 能量曲线（每30秒一个采样点，0-1之间）
        5. 节奏改进建议
        
        请用JSON格式返回结果，包含以下字段：
        overall_pace, avg_response_time, dead_air_segments, energy_curve, suggestions
        """
        
        transcript_text = "\n".join([
            f"[{seg.start_time:.1f}s-{seg.end_time:.1f}s] {seg.text}"
            for seg in transcript_segments
        ])
        
        laughter_info = "\n".join([
            f"[{lm.start_time:.1f}s-{lm.end_time:.1f}s] 笑声强度: {lm.intensity:.2f}"
            for lm in laughter_marks
        ])
        
        user_prompt = f"""
        表演总时长: {duration:.1f}秒
        
        转写内容:
        {transcript_text}
        
        观众笑声标记:
        {laughter_info}
        
        请分析这段表演的节奏特点。
        """
        
        result_str = self._call_openai(system_prompt, user_prompt)
        
        try:
            result = json.loads(result_str)
            return RhythmAnalysis(**result)
        except Exception as e:
            logger.error(f"Error parsing rhythm analysis: {e}")
            return RhythmAnalysis(
                overall_pace="moderate",
                avg_response_time=1.5,
                suggestions=["未能完成节奏分析，请手动检查"]
            )

    def extract_highlights(
        self,
        transcript_segments: List[TranscriptSegment],
        laughter_marks: List[LaughterMark],
        speaker_segments: List[SpeakerSegment]
    ) -> tuple[List[PerformanceHighlight], List[str]]:
        system_prompt = """
        你是一位专业的即兴戏剧评论家和导演。请从以下表演中提取亮点和关键洞察：
        
        亮点类型包括：
        - acceptance (精彩的'是的而且'承接)
        - harmony (演员之间的默契时刻)
        - creativity (创意爆棚的点子)
        - comedy (精彩的喜剧包袱)
        - emotion (动人的情感时刻)
        
        请用JSON格式返回结果，包含highlights数组和key_insights数组。
        每个highlight包含: id, timestamp, description, type, impact (high/medium/low)
        """
        
        transcript_text = "\n".join([
            f"[{seg.start_time:.1f}s] {seg.text}"
            for seg in transcript_segments
        ])
        
        laughter_info = "\n".join([
            f"[{lm.start_time:.1f}s] 笑声强度: {lm.intensity:.2f}"
            for lm in sorted(laughter_marks, key=lambda x: x.intensity, reverse=True)[:10]
        ])
        
        user_prompt = f"""
        转写内容:
        {transcript_text}
        
        最强烈的10次观众笑声:
        {laughter_info}
        
        请提取表演中的亮点和关键洞察。
        """
        
        result_str = self._call_openai(system_prompt, user_prompt)
        
        try:
            result = json.loads(result_str)
            highlights = [PerformanceHighlight(**h) for h in result.get("highlights", [])]
            key_insights = result.get("key_insights", [])
            return highlights, key_insights
        except Exception as e:
            logger.error(f"Error parsing highlights: {e}")
            return [], ["未能提取亮点，请手动分析"]

    def analyze_character_relations(
        self,
        transcript_segments: List[TranscriptSegment]
    ) -> List[CharacterRelation]:
        system_prompt = """
        你是一位专业的戏剧分析师。请从以下即兴戏剧转写中分析角色之间的关系：
        
        关系类型可以是：恋人、朋友、敌人、师徒、家人、同事、陌生人等。
        关系强度用0-1之间的数字表示。
        
        请用JSON格式返回character_relations数组。
        """
        
        transcript_text = "\n".join([
            f"[{seg.start_time:.1f}s] {seg.text}"
            for seg in transcript_segments
        ])
        
        user_prompt = f"""
        转写内容:
        {transcript_text}
        
        请分析角色之间的关系。
        """
        
        result_str = self._call_openai(system_prompt, user_prompt)
        
        try:
            result = json.loads(result_str)
            return [CharacterRelation(**cr) for cr in result.get("character_relations", [])]
        except Exception as e:
            logger.error(f"Error parsing character relations: {e}")
            return []

    def recommend_training_games(
        self,
        rhythm_analysis: RhythmAnalysis,
        highlights: List[PerformanceHighlight],
        key_insights: List[str]
    ) -> List[TrainingGame]:
        system_prompt = """
        你是一位经验丰富的即兴戏剧教练。根据以下分析结果，推荐适合的训练游戏：
        
        请考虑：
        1. 表演中暴露的弱点
        2. 需要加强的技能
        3. 演员们已经擅长的方面（保持和提升）
        
        每个训练游戏包含: name, purpose, duration, instructions, why_recommended
        
        请用JSON格式返回training_recommendations数组。
        """
        
        user_prompt = f"""
        节奏分析:
        - 整体节奏: {rhythm_analysis.overall_pace}
        - 平均响应时间: {rhythm_analysis.avg_response_time:.2f}秒
        - 建议: {', '.join(rhythm_analysis.suggestions)}
        
        表演亮点:
        {', '.join([h.description for h in highlights[:3]])}
        
        关键洞察:
        {', '.join(key_insights)}
        
        请推荐3-5个适合的训练游戏。
        """
        
        result_str = self._call_openai(system_prompt, user_prompt)
        
        try:
            result = json.loads(result_str)
            return [TrainingGame(**tg) for tg in result.get("training_recommendations", [])]
        except Exception as e:
            logger.error(f"Error parsing training recommendations: {e}")
            return []

    def generate_summary(
        self,
        transcript_segments: List[TranscriptSegment],
        highlights: List[PerformanceHighlight],
        rhythm_analysis: RhythmAnalysis
    ) -> str:
        system_prompt = """
        你是一位专业的即兴戏剧复盘撰稿人。请为以下即兴戏剧表演写一段简洁生动的总结：
        
        要求：
        1. 语气轻松、鼓励性强
        2. 突出亮点和进步
        3. 温和地指出可改进之处
        4. 200字以内
        """
        
        transcript_sample = "\n".join([
            f"[{seg.start_time:.1f}s] {seg.text}"
            for seg in transcript_segments[:10]
        ])
        
        highlight_descriptions = "\n".join([
            f"- {h.description}" for h in highlights[:3]
        ])
        
        user_prompt = f"""
        表演转写（前10段）:
        {transcript_sample}
        
        主要亮点:
        {highlight_descriptions}
        
        节奏评价: {rhythm_analysis.overall_pace}
        
        请写一段生动的表演总结。
        """
        
        return self._call_openai(system_prompt, user_prompt)

    def analyze_meeting(
        self,
        transcript_segments: List[TranscriptSegment],
        laughter_marks: List[LaughterMark],
        speaker_segments: List[SpeakerSegment],
        duration: float
    ) -> MeetingAnalysis:
        logger.info("Starting meeting analysis...")
        
        rhythm_analysis = self.analyze_rhythm(transcript_segments, laughter_marks, duration)
        highlights, key_insights = self.extract_highlights(transcript_segments, laughter_marks, speaker_segments)
        character_relations = self.analyze_character_relations(transcript_segments)
        training_recommendations = self.recommend_training_games(rhythm_analysis, highlights, key_insights)
        summary = self.generate_summary(transcript_segments, highlights, rhythm_analysis)
        
        if isinstance(summary, str) and summary.startswith("{"):
            try:
                summary_json = json.loads(summary)
                summary = summary_json.get("summary", summary)
            except:
                pass
        
        logger.info("Meeting analysis completed")
        
        return MeetingAnalysis(
            summary=summary,
            highlights=highlights,
            rhythm_analysis=rhythm_analysis,
            character_relations=character_relations,
            training_recommendations=training_recommendations,
            key_insights=key_insights
        )
