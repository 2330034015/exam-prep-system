#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
分析代理 (AnalyticsAgent)
记录答题记录并生成准确率等统计数据
"""

from datetime import datetime, timedelta
import json
import os
from collections import defaultdict


class AnalyticsAgent:
    def __init__(self, data_manager):
        """
        初始化AnalyticsAgent
        
        Args:
            data_manager: 数据管理器实例
        """
        self.data_manager = data_manager
    
    def record_answer(self, question_id, knowledge_point_id, is_correct, quality_score):
        """
        记录答题记录
        
        Args:
            question_id: 试题ID
            knowledge_point_id: 知识点ID
            is_correct: 是否正确
            quality_score: 质量分（0-5）
            
        Returns:
            bool: 记录是否成功
        """
        return self.data_manager.save_answer_record(
            question_id=question_id,
            knowledge_point_id=knowledge_point_id,
            is_correct=is_correct,
            quality_score=quality_score
        )
    
    def get_knowledge_point_stats(self, knowledge_point_id=None):
        """
        获取知识点统计数据
        
        Args:
            knowledge_point_id: 知识点ID，如果为None则获取所有知识点统计
            
        Returns:
            dict: 知识点统计数据
        """
        return self.data_manager.get_knowledge_point_stats(knowledge_point_id)
    
    def generate_performance_report(self, start_date=None, end_date=None):
        """
        生成学习表现报告
        
        Args:
            start_date: 开始日期字符串 (YYYY-MM-DD)
            end_date: 结束日期字符串 (YYYY-MM-DD)
            
        Returns:
            dict: 学习表现报告
        """
        all_records = self.data_manager.get_answer_records()
        
        # 过滤日期范围内的记录
        filtered_records = []
        for record in all_records:
            record_date = datetime.fromisoformat(record["timestamp"]).date()
            
            if start_date:
                start = datetime.strptime(start_date, "%Y-%m-%d").date()
                if record_date < start:
                    continue
            
            if end_date:
                end = datetime.strptime(end_date, "%Y-%m-%d").date()
                if record_date > end:
                    continue
            
            filtered_records.append(record)
        
        # 计算总体统计
        total_attempts = len(filtered_records)
        correct_attempts = sum(1 for r in filtered_records if r["is_correct"])
        overall_accuracy = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0
        
        # 计算平均质量分
        avg_quality = (sum(r["quality_score"] for r in filtered_records) / total_attempts) if total_attempts > 0 else 0
        
        # 按知识点分组统计
        kp_stats = defaultdict(lambda: {
            "total_attempts": 0,
            "correct_attempts": 0,
            "quality_scores": [],
            "accuracy": 0,
            "avg_quality": 0
        })
        
        for record in filtered_records:
            kp_id = record["knowledge_point_id"]
            kp_stats[kp_id]["total_attempts"] += 1
            if record["is_correct"]:
                kp_stats[kp_id]["correct_attempts"] += 1
            kp_stats[kp_id]["quality_scores"].append(record["quality_score"])
        
        # 计算每个知识点的详细统计
        for kp_id, stats in kp_stats.items():
            stats["accuracy"] = (stats["correct_attempts"] / stats["total_attempts"] * 100) if stats["total_attempts"] > 0 else 0
            stats["avg_quality"] = (sum(stats["quality_scores"]) / stats["total_attempts"]) if stats["total_attempts"] > 0 else 0
            del stats["quality_scores"]  # 移除原始分数列表
        
        # 按日期分组统计（用于趋势分析）
        daily_stats = defaultdict(lambda: {
            "total_attempts": 0,
            "correct_attempts": 0,
            "accuracy": 0,
            "avg_quality": 0,
            "quality_scores": []
        })
        
        for record in filtered_records:
            date_str = datetime.fromisoformat(record["timestamp"]).strftime("%Y-%m-%d")
            daily_stats[date_str]["total_attempts"] += 1
            if record["is_correct"]:
                daily_stats[date_str]["correct_attempts"] += 1
            daily_stats[date_str]["quality_scores"].append(record["quality_score"])
        
        # 计算每日统计
        for date_str, stats in daily_stats.items():
            stats["accuracy"] = (stats["correct_attempts"] / stats["total_attempts"] * 100) if stats["total_attempts"] > 0 else 0
            stats["avg_quality"] = (sum(stats["quality_scores"]) / stats["total_attempts"]) if stats["total_attempts"] > 0 else 0
            del stats["quality_scores"]
        
        # 找出薄弱知识点（正确率低于60%）
        weak_points = []
        for kp_id, stats in kp_stats.items():
            if stats["accuracy"] < 60 and stats["total_attempts"] >= 3:  # 至少有3次尝试
                weak_points.append({
                    "knowledge_point_id": kp_id,
                    "accuracy": stats["accuracy"],
                    "attempts": stats["total_attempts"]
                })
        
        # 排序薄弱知识点（按正确率从低到高）
        weak_points.sort(key=lambda x: x["accuracy"])
        
        # 找出表现最好的知识点
        strong_points = []
        for kp_id, stats in kp_stats.items():
            if stats["accuracy"] >= 80 and stats["total_attempts"] >= 3:  # 至少有3次尝试
                strong_points.append({
                    "knowledge_point_id": kp_id,
                    "accuracy": stats["accuracy"],
                    "attempts": stats["total_attempts"]
                })
        
        # 排序强知识点（按正确率从高到低）
        strong_points.sort(key=lambda x: x["accuracy"], reverse=True)
        
        # 生成总体评价
        if overall_accuracy >= 85:
            overall_evaluation = "学习表现优秀！继续保持当前的学习方法和节奏。"
        elif overall_accuracy >= 70:
            overall_evaluation = "学习表现良好。建议关注薄弱知识点，适当增加练习。"
        elif overall_accuracy >= 60:
            overall_evaluation = "学习表现一般。需要加强薄弱知识点的复习，调整学习方法。"
        else:
            overall_evaluation = "学习表现需要提高。建议重新规划学习计划，重点攻克薄弱环节。"
        
        return {
            "report_period": {
                "start_date": start_date or "全部时间",
                "end_date": end_date or "全部时间"
            },
            "summary": {
                "total_attempts": total_attempts,
                "correct_attempts": correct_attempts,
                "overall_accuracy": round(overall_accuracy, 2),
                "average_quality_score": round(avg_quality, 2),
                "evaluation": overall_evaluation
            },
            "knowledge_point_analysis": {
                "total_knowledge_points": len(kp_stats),
                "stats_by_knowledge_point": dict(kp_stats),
                "weak_points": weak_points[:5],  # 前5个薄弱点
                "strong_points": strong_points[:5]  # 前5个强项
            },
            "daily_trends": dict(daily_stats),
            "recommendations": self._generate_recommendations(weak_points, daily_stats)
        }
    
    def _generate_recommendations(self, weak_points, daily_stats):
        """
        基于分析生成学习建议
        
        Args:
            weak_points: 薄弱知识点列表
            daily_stats: 每日统计数据
            
        Returns:
            list: 学习建议列表
        """
        recommendations = []
        
        # 针对薄弱知识点的建议
        if weak_points:
            recommendations.append(
                f"重点复习{len(weak_points)}个薄弱知识点，建议为每个知识点增加额外的练习次数。"
            )
        
        # 分析学习连续性
        if daily_stats:
            sorted_dates = sorted(daily_stats.keys())
            consecutive_days = 1
            max_consecutive = 1
            
            for i in range(1, len(sorted_dates)):
                prev_date = datetime.strptime(sorted_dates[i-1], "%Y-%m-%d").date()
                curr_date = datetime.strptime(sorted_dates[i], "%Y-%m-%d").date()
                
                if (curr_date - prev_date).days == 1:
                    consecutive_days += 1
                    max_consecutive = max(max_consecutive, consecutive_days)
                else:
                    consecutive_days = 1
            
            if max_consecutive < 3:
                recommendations.append("建议保持每日学习习惯，连续学习有助于知识巩固。")
        
        # 通用建议
        recommendations.append("定期复习错题，使用间隔重复方法巩固记忆。")
        recommendations.append("根据系统安排的复习计划，按时完成复习任务。")
        recommendations.append("学习后及时进行小测验，检验学习效果。")
        
        return recommendations
    
    def get_knowledge_point_mastery_level(self, knowledge_point_id):
        """
        获取知识点的掌握程度
        
        Args:
            knowledge_point_id: 知识点ID
            
        Returns:
            dict: 掌握程度信息
        """
        stats = self.data_manager.get_knowledge_point_stats(knowledge_point_id)
        
        if not stats or stats.get("total_attempts", 0) == 0:
            return {
                "knowledge_point_id": knowledge_point_id,
                "mastery_level": "未开始",
                "mastery_score": 0,
                "total_attempts": 0,
                "accuracy": 0,
                "last_attempt_date": None
            }
        
        accuracy = stats.get("correct_attempts", 0) / stats.get("total_attempts", 1) * 100
        attempts = stats.get("total_attempts", 0)
        
        # 计算掌握分数（基于正确率和尝试次数）
        if attempts < 3:
            mastery_score = min(100, accuracy * 0.7)  # 尝试次数少时，分数适当降低
        else:
            mastery_score = min(100, accuracy)
        
        # 确定掌握等级
        if mastery_score >= 90:
            mastery_level = "精通"
        elif mastery_score >= 80:
            mastery_level = "熟练"
        elif mastery_score >= 70:
            mastery_level = "良好"
        elif mastery_score >= 60:
            mastery_level = "及格"
        else:
            mastery_level = "需要加强"
        
        return {
            "knowledge_point_id": knowledge_point_id,
            "mastery_level": mastery_level,
            "mastery_score": round(mastery_score, 2),
            "total_attempts": attempts,
            "accuracy": round(accuracy, 2),
            "last_attempt_date": stats.get("last_attempt_date")
        }
    
    def generate_study_time_analysis(self):
        """
        分析学习时间分布
        
        Returns:
            dict: 学习时间分析
        """
        study_records = self.data_manager.get_study_records()
        
        # 按日期分组统计学习时间
        daily_time = defaultdict(int)
        for record in study_records:
            date_str = datetime.fromisoformat(record["timestamp"]).strftime("%Y-%m-%d")
            daily_time[date_str] += record["duration_minutes"]
        
        # 计算总学习时间
        total_study_time = sum(record["duration_minutes"] for record in study_records)
        
        # 计算平均每日学习时间
        if daily_time:
            avg_daily_time = total_study_time / len(daily_time)
        else:
            avg_daily_time = 0
        
        # 按知识点统计学习时间
        kp_time = defaultdict(int)
        for record in study_records:
            kp_time[record["knowledge_point_id"]] += record["duration_minutes"]
        
        # 按章节统计学习时间
        chapter_time = defaultdict(int)
        for record in study_records:
            chapter_time[record["chapter_id"]] += record["duration_minutes"]
        
        return {
            "total_study_time_minutes": total_study_time,
            "average_daily_time_minutes": round(avg_daily_time, 2),
            "daily_study_time": dict(daily_time),
            "time_by_knowledge_point": dict(kp_time),
            "time_by_chapter": dict(chapter_time)
        }
    
    def export_analytics_data(self, file_path=None):
        """
        导出分析数据
        
        Args:
            file_path: 导出文件路径
            
        Returns:
            str: 导出文件路径
        """
        if not file_path:
            # 默认导出路径
            export_dir = os.path.join(self.data_manager.data_dir, "exports")
            if not os.path.exists(export_dir):
                os.makedirs(export_dir)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = os.path.join(export_dir, f"analytics_export_{timestamp}.json")
        
        # 收集所有分析数据
        export_data = {
            "export_time": datetime.now().isoformat(),
            "answer_records": self.data_manager.get_answer_records(),
            "study_records": self.data_manager.get_study_records(),
            "knowledge_point_stats": self.data_manager.get_knowledge_point_stats(),
            "performance_report": self.generate_performance_report()
        }
        
        # 保存到文件
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            return file_path
        except Exception as e:
            raise RuntimeError(f"导出数据失败: {str(e)}")