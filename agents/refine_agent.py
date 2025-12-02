#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
改进/笔记代理 (RefineAgent)
把错题转化为复习笔记并提出针对性建议
"""

from datetime import datetime
import json
import os
from collections import defaultdict


class RefineAgent:
    def __init__(self, data_manager, content_agent):
        """
        初始化RefineAgent
        
        Args:
            data_manager: 数据管理器实例
            content_agent: 资料管理代理实例
        """
        self.data_manager = data_manager
        self.content_agent = content_agent
    
    def create_review_note(self, question_id, user_answer, correct_answer, explanation=None):
        """
        为错题创建复习笔记
        
        Args:
            question_id: 试题ID
            user_answer: 用户答案
            correct_answer: 正确答案
            explanation: 解释（可选）
            
        Returns:
            dict: 创建的笔记信息
        """
        # 获取试题信息
        question = self.content_agent.get_question(question_id)
        if not question:
            raise ValueError(f"试题ID不存在: {question_id}")
        
        knowledge_point_id = question.get("knowledge_point_id")
        knowledge_point = self.content_agent.get_knowledge_point(knowledge_point_id)
        chapter = self.content_agent.get_chapter(knowledge_point.get("chapter_id")) if knowledge_point else None
        
        # 生成笔记内容
        note_content = self._generate_note_content(
            question=question,
            user_answer=user_answer,
            correct_answer=correct_answer,
            explanation=explanation,
            knowledge_point=knowledge_point,
            chapter=chapter
        )
        
        # 保存笔记
        note = {
            "note_id": f"note_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            "question_id": question_id,
            "knowledge_point_id": knowledge_point_id,
            "chapter_id": chapter.get("chapter_id") if chapter else None,
            "creation_time": datetime.now().isoformat(),
            "content": note_content,
            "review_count": 0,
            "last_review_time": None,
            "importance": self._calculate_importance(question, knowledge_point)
        }
        
        # 保存到数据管理器
        self.data_manager.save_review_note(note)
        
        # 更新知识点的错误计数
        self.data_manager.update_knowledge_point_error_count(knowledge_point_id)
        
        return note
    
    def _generate_note_content(self, question, user_answer, correct_answer, explanation, knowledge_point, chapter):
        """
        生成笔记内容
        
        Args:
            question: 试题信息
            user_answer: 用户答案
            correct_answer: 正确答案
            explanation: 解释
            knowledge_point: 知识点信息
            chapter: 章节信息
            
        Returns:
            str: 笔记内容
        """
        note_parts = []
        
        # 标题部分
        note_parts.append("# 错题复习笔记")
        note_parts.append("")
        
        # 基本信息
        if chapter:
            note_parts.append(f"**章节**: {chapter.get('title')}")
        if knowledge_point:
            note_parts.append(f"**知识点**: {knowledge_point.get('title')}")
        note_parts.append(f"**创建时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        note_parts.append("")
        
        # 题目信息
        note_parts.append("## 题目")
        note_parts.append(question.get("content"))
        note_parts.append("")
        
        # 选项信息（如果有）
        if "options" in question and question["options"]:
            note_parts.append("### 选项")
            for key, value in question["options"].items():
                note_parts.append(f"- {key}: {value}")
            note_parts.append("")
        
        # 答案对比
        note_parts.append("## 答案对比")
        note_parts.append(f"**你的答案**: {user_answer}")
        note_parts.append(f"**正确答案**: {correct_answer}")
        note_parts.append("")
        
        # 解释部分
        note_parts.append("## 解释")
        if explanation:
            note_parts.append(explanation)
        else:
            # 如果没有提供解释，生成基本解释
            note_parts.append("这道题考察了对知识点的理解和应用。")
            note_parts.append("")
            note_parts.append("### 可能的错误原因：")
            note_parts.append("- 概念理解不透彻")
            note_parts.append("- 忽略了题目中的关键细节")
            note_parts.append("- 应用知识时出现偏差")
        note_parts.append("")
        
        # 复习建议
        note_parts.append("## 复习建议")
        if knowledge_point:
            note_parts.append(f"- 重新学习 {knowledge_point.get('title')} 相关内容")
        if chapter:
            note_parts.append(f"- 重点阅读 {chapter.get('title')} 章节中的相关部分")
        note_parts.append("- 多做同类题型的练习题")
        note_parts.append("- 尝试用自己的话解释该知识点")
        note_parts.append("")
        
        # 记忆技巧
        note_parts.append("## 记忆技巧")
        note_parts.append("可以尝试以下方法加强记忆：")
        note_parts.append("- 制作思维导图梳理知识点")
        note_parts.append("- 定期复习这道错题")
        note_parts.append("- 将知识点与实际例子联系起来")
        note_parts.append("")
        
        return "\n".join(note_parts)
    
    def _calculate_importance(self, question, knowledge_point):
        """
        计算笔记重要性
        
        Args:
            question: 试题信息
            knowledge_point: 知识点信息
            
        Returns:
            int: 重要性评分（1-5）
        """
        importance = 3  # 默认中等重要性
        
        # 根据试题难度调整
        if question.get("difficulty", "medium") == "hard":
            importance += 1
        elif question.get("difficulty") == "easy":
            importance -= 1
        
        # 根据知识点重要性调整
        if knowledge_point and knowledge_point.get("importance", "medium") == "high":
            importance += 1
        
        # 确保重要性在1-5范围内
        return max(1, min(5, importance))
    
    def generate_study_suggestions(self, knowledge_point_id):
        """
        生成针对性学习建议
        
        Args:
            knowledge_point_id: 知识点ID
            
        Returns:
            list: 学习建议列表
        """
        suggestions = []
        
        # 获取知识点信息
        knowledge_point = self.content_agent.get_knowledge_point(knowledge_point_id)
        if not knowledge_point:
            return ["知识点不存在，无法生成建议"]
        
        # 获取相关章节
        chapter = self.content_agent.get_chapter(knowledge_point.get("chapter_id"))
        
        # 获取该知识点的答题统计
        stats = self.data_manager.get_knowledge_point_stats(knowledge_point_id)
        accuracy = (stats.get("correct_attempts", 0) / stats.get("total_attempts", 1)) * 100 if stats else 0
        
        suggestions.append(f"### {knowledge_point.get('title')} - 学习建议")
        
        if accuracy < 50:
            suggestions.append("1. **基础巩固**：从头重新学习该知识点的基础概念")
            suggestions.append(f"2. **章节复习**：重点阅读《{chapter.get('title')}》章节中关于本知识点的详细内容")
            suggestions.append("3. **分步学习**：将复杂概念拆分为更小的部分，逐一理解")
            suggestions.append("4. **简单练习**：先从基础难度的题目开始练习，逐步提高")
            suggestions.append("5. **概念图绘制**：尝试用思维导图梳理知识点间的关系")
        elif accuracy < 70:
            suggestions.append("1. **弱点强化**：针对错误率高的具体题型进行专项练习")
            suggestions.append("2. **案例分析**：寻找与该知识点相关的典型案例进行分析")
            suggestions.append("3. **对比学习**：将相关知识点进行对比，明确区别与联系")
            suggestions.append("4. **错题重做**：重新做之前做错的题目，检验是否真正掌握")
        else:
            suggestions.append("1. **拓展学习**：探索该知识点的进阶内容和应用场景")
            suggestions.append("2. **综合练习**：尝试综合性题目，提高知识点的实际应用能力")
            suggestions.append("3. **知识迁移**：思考如何将该知识点应用到其他领域")
            suggestions.append("4. **教学相长**：尝试向他人解释该知识点，加深理解")
        
        # 添加通用建议
        suggestions.append("\n### 通用学习策略")
        suggestions.append("1. **定期复习**：使用间隔重复法，在合适的时间点进行复习")
        suggestions.append("2. **主动回忆**：学习后不立即复习，先尝试回忆所学内容")
        suggestions.append("3. **错题整理**：将错题整理成笔记，方便后续复习")
        suggestions.append("4. **学习记录**：记录学习时间和进度，保持学习连续性")
        
        return suggestions
    
    def recommend_review_materials(self, knowledge_point_id):
        """
        推荐复习资料
        
        Args:
            knowledge_point_id: 知识点ID
            
        Returns:
            list: 推荐的复习资料
        """
        recommendations = []
        
        # 获取知识点信息
        knowledge_point = self.content_agent.get_knowledge_point(knowledge_point_id)
        if not knowledge_point:
            return ["知识点不存在，无法推荐资料"]
        
        # 获取相关章节
        chapter = self.content_agent.get_chapter(knowledge_point.get("chapter_id"))
        
        recommendations.append(f"### {knowledge_point.get('title')} - 推荐复习资料")
        
        # 推荐章节内容
        if chapter:
            recommendations.append(f"1. **章节阅读**：《{chapter.get('title')}》章节 - {knowledge_point.get('title')} 相关部分")
        
        # 推荐相关题目
        related_questions = self.content_agent.get_questions_by_knowledge_point(knowledge_point_id)
        if related_questions:
            # 按难度分类推荐
            easy_questions = [q for q in related_questions if q.get("difficulty") == "easy"]
            medium_questions = [q for q in related_questions if q.get("difficulty") == "medium"]
            hard_questions = [q for q in related_questions if q.get("difficulty") == "hard"]
            
            if easy_questions:
                recommendations.append(f"2. **基础练习**：{len(easy_questions)}道简单难度相关题目")
            if medium_questions:
                recommendations.append(f"3. **巩固练习**：{len(medium_questions)}道中等难度相关题目")
            if hard_questions:
                recommendations.append(f"4. **挑战练习**：{len(hard_questions)}道高难度相关题目")
        
        # 推荐相关笔记
        related_notes = self.data_manager.get_review_notes_by_knowledge_point(knowledge_point_id)
        if related_notes:
            recommendations.append(f"5. **错题笔记**：{len(related_notes)}篇相关错题笔记")
        
        # 推荐拓展资源
        if knowledge_point.get("resources"):
            recommendations.append("\n### 拓展学习资源")
            for i, resource in enumerate(knowledge_point["resources"], 1):
                recommendations.append(f"{i}. {resource}")
        
        return recommendations
    
    def get_important_notes(self, limit=10):
        """
        获取重要的复习笔记
        
        Args:
            limit: 返回笔记数量限制
            
        Returns:
            list: 重要笔记列表
        """
        all_notes = self.data_manager.get_all_review_notes()
        
        # 按重要性和创建时间排序
        sorted_notes = sorted(
            all_notes,
            key=lambda x: (x.get("importance", 3), x.get("creation_time")),
            reverse=True
        )
        
        return sorted_notes[:limit]
    
    def get_notes_due_for_review(self):
        """
        获取需要复习的笔记
        
        Returns:
            list: 需要复习的笔记列表
        """
        all_notes = self.data_manager.get_all_review_notes()
        due_notes = []
        
        current_time = datetime.now()
        
        for note in all_notes:
            # 基于复习次数计算下次复习时间（简化版间隔重复）
            review_count = note.get("review_count", 0)
            last_review = note.get("last_review_time")
            
            # 计算建议的复习间隔（天数）
            if review_count == 0:
                # 新笔记，1天后复习
                days_due = 1
            elif review_count == 1:
                # 第一次复习后，3天后复习
                days_due = 3
            elif review_count == 2:
                # 第二次复习后，7天后复习
                days_due = 7
            elif review_count == 3:
                # 第三次复习后，14天后复习
                days_due = 14
            else:
                # 更多次复习后，30天后复习
                days_due = 30
            
            # 计算下次复习日期
            if last_review:
                last_review_date = datetime.fromisoformat(last_review)
                next_review_date = last_review_date + timedelta(days=days_due)
            else:
                # 从未复习过，从创建日期开始计算
                creation_date = datetime.fromisoformat(note.get("creation_time"))
                next_review_date = creation_date + timedelta(days=days_due)
            
            # 检查是否需要复习
            if current_time >= next_review_date:
                due_notes.append({
                    "note": note,
                    "days_overdue": (current_time - next_review_date).days
                })
        
        # 按逾期天数排序
        due_notes.sort(key=lambda x: x["days_overdue"], reverse=True)
        
        # 返回笔记内容，不包含逾期天数信息
        return [item["note"] for item in due_notes]
    
    def mark_note_as_reviewed(self, note_id):
        """
        标记笔记已复习
        
        Args:
            note_id: 笔记ID
            
        Returns:
            bool: 更新是否成功
        """
        return self.data_manager.update_review_note(
            note_id=note_id,
            updates={
                "review_count": lambda current: (current or 0) + 1,
                "last_review_time": datetime.now().isoformat()
            }
        )
    
    def get_learning_summary(self):
        """
        获取学习总结
        
        Returns:
            dict: 学习总结信息
        """
        # 获取所有笔记
        all_notes = self.data_manager.get_all_review_notes()
        
        # 按知识点分组统计错题
        kp_error_count = defaultdict(int)
        for note in all_notes:
            kp_id = note.get("knowledge_point_id")
            if kp_id:
                kp_error_count[kp_id] += 1
        
        # 获取前5个错误最多的知识点
        top_error_kps = sorted(
            kp_error_count.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        # 准备详细信息
        error_summary = []
        for kp_id, count in top_error_kps:
            kp = self.content_agent.get_knowledge_point(kp_id)
            if kp:
                error_summary.append({
                    "knowledge_point_id": kp_id,
                    "knowledge_point_title": kp.get("title"),
                    "error_count": count
                })
        
        # 计算总体统计
        total_notes = len(all_notes)
        reviewed_notes = sum(1 for note in all_notes if note.get("review_count", 0) > 0)
        review_rate = (reviewed_notes / total_notes * 100) if total_notes > 0 else 0
        
        # 获取待复习的笔记数量
        due_notes = self.get_notes_due_for_review()
        
        return {
            "total_review_notes": total_notes,
            "reviewed_notes": reviewed_notes,
            "review_rate": round(review_rate, 2),
            "notes_due_for_review": len(due_notes),
            "top_error_knowledge_points": error_summary,
            "recommendation": self._generate_learning_recommendation(
                total_notes,
                reviewed_notes,
                len(due_notes),
                error_summary
            )
        }
    
    def _generate_learning_recommendation(self, total_notes, reviewed_notes, due_notes_count, error_summary):
        """
        生成学习建议
        
        Args:
            total_notes: 总笔记数
            reviewed_notes: 已复习笔记数
            due_notes_count: 待复习笔记数
            error_summary: 错误统计摘要
            
        Returns:
            str: 学习建议
        """
        recommendations = []
        
        if due_notes_count > 0:
            recommendations.append(f"您有 {due_notes_count} 篇笔记需要复习，建议优先安排时间完成复习。")
        
        if total_notes > 0 and reviewed_notes / total_notes < 0.5:
            recommendations.append("建议提高笔记复习频率，加强对知识点的巩固。")
        
        if error_summary:
            recommendations.append(
                f"建议重点关注{len(error_summary)}个错误率较高的知识点，这些是您的薄弱环节。"
            )
        
        if not recommendations:
            recommendations.append("您的学习状态良好，继续保持当前的学习和复习习惯。")
        
        return " ".join(recommendations)

# 导入需要的模块
from datetime import timedelta