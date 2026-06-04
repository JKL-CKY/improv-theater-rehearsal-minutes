import logging
from typing import Optional
from datetime import datetime
import markdown as md_lib

from .models import MeetingRecord, MeetingAnalysis

logger = logging.getLogger(__name__)


class MarkdownGenerator:
    @staticmethod
    def _format_time(seconds: float) -> str:
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"

    @staticmethod
    def _get_pace_emoji(pace: str) -> str:
        pace_map = {
            "fast": "⚡",
            "moderate": "🚶",
            "slow": "🐢"
        }
        return pace_map.get(pace.lower(), "🎭")

    @staticmethod
    def _get_impact_emoji(impact: str) -> str:
        impact_map = {
            "high": "🌟",
            "medium": "✨",
            "low": "💫"
        }
        return impact_map.get(impact.lower(), "⭐")

    @staticmethod
    def _get_type_emoji(type_str: str) -> str:
        type_map = {
            "acceptance": "🤝",
            "harmony": "🎯",
            "creativity": "💡",
            "comedy": "😂",
            "emotion": "❤️"
        }
        return type_map.get(type_str.lower(), "🎭")

    @staticmethod
    def _get_relation_strength_bar(strength: float) -> str:
        filled = int(strength * 5)
        empty = 5 - filled
        return "█" * filled + "░" * empty

    @staticmethod
    def generate_markdown(record: MeetingRecord) -> str:
        analysis = record.analysis
        if not analysis:
            return "# 复盘纪要\n\n暂无分析数据"

        date_str = record.date.strftime("%Y年%m月%d日 %H:%M")
        
        md_content = []
        
        md_content.append(f"# 🎭 \"是的，而且\"复盘纪要")
        md_content.append(f"")
        md_content.append(f"## 📋 基本信息")
        md_content.append(f"")
        md_content.append(f"| 项目 | 内容 |")
        md_content.append(f"|------|------|")
        md_content.append(f"| **演出名称** | {record.title} |")
        md_content.append(f"| **复盘时间** | {date_str} |")
        md_content.append(f"| **参与人员** | {', '.join(record.participants) if record.participants else '待定'} |")
        md_content.append(f"| **笑声标记** | {len(record.laughter_marks)} 次 |")
        md_content.append(f"| **转写片段** | {len(record.transcript_segments)} 段 |")
        md_content.append(f"")
        
        md_content.append(f"## 📝 演出总结")
        md_content.append(f"")
        md_content.append(f"> {analysis.summary}")
        md_content.append(f"")
        
        md_content.append(f"## 🎯 关键洞察")
        md_content.append(f"")
        for i, insight in enumerate(analysis.key_insights, 1):
            md_content.append(f"{i}. 💡 {insight}")
        md_content.append(f"")
        
        md_content.append(f"## 🌟 表演亮点")
        md_content.append(f"")
        if analysis.highlights:
            for hl in analysis.highlights:
                time_str = MarkdownGenerator._format_time(hl.timestamp)
                type_emoji = MarkdownGenerator._get_type_emoji(hl.type)
                impact_emoji = MarkdownGenerator._get_impact_emoji(hl.impact)
                md_content.append(f"### {type_emoji} [{time_str}] {impact_emoji} {hl.description}")
                md_content.append(f"")
                md_content.append(f"- **类型**: {hl.type}")
                md_content.append(f"- **影响**: {hl.impact}")
                md_content.append(f"")
        else:
            md_content.append("暂无亮点记录")
            md_content.append(f"")
        
        md_content.append(f"## 🎵 节奏分析")
        md_content.append(f"")
        pace_emoji = MarkdownGenerator._get_pace_emoji(analysis.rhythm_analysis.overall_pace)
        md_content.append(f"- **整体节奏**: {pace_emoji} {analysis.rhythm_analysis.overall_pace}")
        md_content.append(f"- **平均响应时间**: {analysis.rhythm_analysis.avg_response_time:.2f} 秒")
        md_content.append(f"")
        
        if analysis.rhythm_analysis.energy_curve:
            md_content.append(f"### 📊 能量曲线")
            md_content.append(f"")
            md_content.append("```")
            for i, energy in enumerate(analysis.rhythm_analysis.energy_curve):
                bar = "█" * int(energy * 20)
                md_content.append(f"第{i+1}段: {bar} {energy:.2f}")
            md_content.append("```")
            md_content.append(f"")
        
        if analysis.rhythm_analysis.dead_air_segments:
            md_content.append(f"### ⏸️ 冷场片段")
            md_content.append(f"")
            for seg in analysis.rhythm_analysis.dead_air_segments:
                start = MarkdownGenerator._format_time(seg.get("start", 0))
                end = MarkdownGenerator._format_time(seg.get("end", 0))
                duration = seg.get("duration", 0)
                reason = seg.get("reason", "未知原因")
                md_content.append(f"- [{start}-{end}] {duration:.1f}秒 - {reason}")
            md_content.append(f"")
        
        if analysis.rhythm_analysis.suggestions:
            md_content.append(f"### 💭 节奏改进建议")
            md_content.append(f"")
            for i, suggestion in enumerate(analysis.rhythm_analysis.suggestions, 1):
                md_content.append(f"{i}. {suggestion}")
            md_content.append(f"")
        
        md_content.append(f"## 👥 角色关系分析")
        md_content.append(f"")
        if analysis.character_relations:
            for cr in analysis.character_relations:
                bar = MarkdownGenerator._get_relation_strength_bar(cr.strength)
                md_content.append(f"### {cr.character1} ↔ {cr.character2}")
                md_content.append(f"")
                md_content.append(f"- **关系类型**: {cr.relation_type}")
                md_content.append(f"- **关系强度**: {bar} {cr.strength:.2f}")
                if cr.description:
                    md_content.append(f"- **描述**: {cr.description}")
                md_content.append(f"")
        else:
            md_content.append("暂无角色关系分析")
            md_content.append(f"")
        
        md_content.append(f"## 🎮 下次训练游戏推荐")
        md_content.append(f"")
        if analysis.training_recommendations:
            for i, game in enumerate(analysis.training_recommendations, 1):
                md_content.append(f"### {i}. 🎲 {game.name}")
                md_content.append(f"")
                md_content.append(f"- **目的**: {game.purpose}")
                md_content.append(f"- **时长**: {game.duration}")
                md_content.append(f"- **玩法**: {game.instructions}")
                md_content.append(f"- **推荐理由**: {game.why_recommended}")
                md_content.append(f"")
        else:
            md_content.append("暂无训练推荐")
            md_content.append(f"")
        
        md_content.append(f"## 😂 观众笑声标记")
        md_content.append(f"")
        if record.laughter_marks:
            md_content.append("| 时间 | 时长 | 强度 |")
            md_content.append("|------|------|------|")
            for lm in sorted(record.laughter_marks, key=lambda x: x.start_time):
                start = MarkdownGenerator._format_time(lm.start_time)
                end = MarkdownGenerator._format_time(lm.end_time)
                duration = lm.end_time - lm.start_time
                intensity_bar = MarkdownGenerator._get_relation_strength_bar(lm.intensity)
                md_content.append(f"| {start}-{end} | {duration:.1f}秒 | {intensity_bar} {lm.intensity:.2f} |")
            md_content.append(f"")
        else:
            md_content.append("暂无笑声标记")
            md_content.append(f"")
        
        if record.speaker_segments:
            md_content.append(f"## 🗣️ 发言统计")
            md_content.append(f"")
            
            from collections import defaultdict
            speaker_stats = defaultdict(lambda: {"duration": 0.0, "count": 0, "role": "unknown"})
            
            for seg in record.speaker_segments:
                speaker_stats[seg.speaker_id]["duration"] += seg.end_time - seg.start_time
                speaker_stats[seg.speaker_id]["count"] += 1
                speaker_stats[seg.speaker_id]["role"] = seg.role
            
            md_content.append("| 说话人 | 角色 | 发言次数 | 总时长 |")
            md_content.append("|--------|------|----------|--------|")
            for speaker_id, stats in sorted(speaker_stats.items(), key=lambda x: x[1]["duration"], reverse=True):
                role_emoji = "🎬" if stats["role"] == "director" else "🎭" if stats["role"] == "actor" else "❓"
                md_content.append(f"| {speaker_id} | {role_emoji} {stats['role']} | {stats['count']} | {stats['duration']:.1f}秒 |")
            md_content.append(f"")
        
        md_content.append(f"---")
        md_content.append(f"")
        md_content.append(f"*本纪要由 \"是的，而且\" 复盘系统自动生成* 🎭")
        
        return "\n".join(md_content)

    @staticmethod
    def markdown_to_html(markdown_text: str) -> str:
        html_template = """
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>即兴戏剧复盘纪要</title>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
                    line-height: 1.8;
                    color: #333;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                }}
                .container {{
                    background: white;
                    border-radius: 16px;
                    padding: 40px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                }}
                h1 {{
                    color: #764ba2;
                    border-bottom: 3px solid #667eea;
                    padding-bottom: 15px;
                    margin-top: 0;
                }}
                h2 {{
                    color: #667eea;
                    margin-top: 30px;
                    border-left: 4px solid #764ba2;
                    padding-left: 15px;
                }}
                h3 {{
                    color: #5a67d8;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                    border-radius: 8px;
                    overflow: hidden;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }}
                th, td {{
                    padding: 12px 15px;
                    text-align: left;
                    border-bottom: 1px solid #eee;
                }}
                th {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    font-weight: 600;
                }}
                tr:hover {{
                    background: #f8f9ff;
                }}
                blockquote {{
                    border-left: 4px solid #667eea;
                    padding: 15px 20px;
                    margin: 20px 0;
                    background: #f0f4ff;
                    border-radius: 0 8px 8px 0;
                    font-style: italic;
                    color: #555;
                }}
                code {{
                    background: #f4f4f4;
                    padding: 2px 6px;
                    border-radius: 4px;
                    font-family: 'Courier New', monospace;
                    color: #e53e3e;
                }}
                pre {{
                    background: #2d3748;
                    color: #e2e8f0;
                    padding: 20px;
                    border-radius: 8px;
                    overflow-x: auto;
                }}
                pre code {{
                    background: none;
                    color: inherit;
                    padding: 0;
                }}
                hr {{
                    border: none;
                    border-top: 2px dashed #ddd;
                    margin: 30px 0;
                }}
                .emoji {{
                    font-size: 1.2em;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                {content}
            </div>
        </body>
        </html>
        """
        
        html_content = md_lib.markdown(
            markdown_text,
            extensions=['tables', 'fenced_code', 'nl2br']
        )
        
        return html_template.format(content=html_content)
