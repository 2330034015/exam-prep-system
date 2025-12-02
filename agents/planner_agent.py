#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
任务规划代理 (PlannerAgent)
负责把考试范围和时间拆成每日任务
"""

from datetime import datetime, timedelta
import math


class PlannerAgent:
    def __init__(self, content_agent):
        """
        初始化PlannerAgent
        
        Args:
            content_agent: 资料管理代理实例
        """
        self.content_agent = content_agent
    
    def generate_study_plan(self, exam_date_str, start_date_str=None):
        """
        生成学习计划
        
        Args:
            exam_date_str: 考试日期字符串 (YYYY-MM-DD)
            start_date_str: 开始学习日期字符串 (YYYY-MM-DD)，默认为今天
            
        Returns:
            list: 每日任务列表
        """
        # 解析日期
        try:
            exam_date = datetime.strptime(exam_date_str, "%Y-%m-%d").date()
            if start_date_str:
                start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            else:
                start_date = datetime.now().date()
        except ValueError:
            raise ValueError("日期格式错误，请使用 YYYY-MM-DD 格式")
        
        # 验证日期有效性
        if exam_date <= start_date:
            raise ValueError("考试日期必须晚于开始日期")
        
        # 计算学习天数（减去周末？这里简化处理，包含周末）
        days_diff = (exam_date - start_date).days
        if days_diff <= 0:
            raise ValueError("学习时间不足，请调整考试日期")
        
        # 获取所有知识点
        all_knowledge_points = self.content_agent.get_all_knowledge_points()
        
        if not all_knowledge_points:
            raise ValueError("没有可用的知识点，请先加载课程资料")
        
        # 计算每天需要学习的知识点数量
        points_per_day = max(1, math.ceil(len(all_knowledge_points) / days_diff))
        
        # 生成每日任务
        daily_tasks = []
        current_date = start_date
        point_index = 0
        
        while current_date <= exam_date and point_index < len(all_knowledge_points):
            # 为当天分配知识点
            end_index = min(point_index + points_per_day, len(all_knowledge_points))
            day_points = all_knowledge_points[point_index:end_index]
            
            # 按章节分组
            chapter_tasks = {}
            for point in day_points:
                chapter_id = point["chapter_id"]
                if chapter_id not in chapter_tasks:
                    chapter_info = self.content_agent.get_chapter_by_id(chapter_id)
                    chapter_tasks[chapter_id] = {
                        "chapter_id": chapter_id,
                        "chapter_name": chapter_info["name"] if chapter_info else f"章节{chapter_id}",
                        "knowledge_points": []
                    }
                chapter_tasks[chapter_id]["knowledge_points"].append({
                    "id": point["id"],
                    "name": point["name"]
                })
            
            # 创建每日任务
            daily_task = {
                "date": current_date.strftime("%Y-%m-%d"),
                "day_of_week": self._get_day_of_week(current_date),
                "total_points": len(day_points),
                "chapters": list(chapter_tasks.values()),
                "estimated_time_minutes": len(day_points) * 30,  # 假设每个知识点需要30分钟
                "completed": False
            }
            
            daily_tasks.append(daily_task)
            
            # 准备下一天
            current_date += timedelta(days=1)
            point_index = end_index
        
        # 如果还有剩余时间，安排复习任务
        while current_date <= exam_date:
            review_task = {
                "date": current_date.strftime("%Y-%m-%d"),
                "day_of_week": self._get_day_of_week(current_date),
                "total_points": 0,
                "chapters": [],
                "estimated_time_minutes": 120,  # 复习时间2小时
                "completed": False,
                "is_review": True
            }
            daily_tasks.append(review_task)
            current_date += timedelta(days=1)
        
        return daily_tasks
    
    def _get_day_of_week(self, date):
        """
        获取日期对应的星期
        
        Args:
            date: 日期对象
            
        Returns:
            str: 星期几
        """
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        return weekdays[date.weekday()]
    
    def adjust_plan_based_on_progress(self, current_plan, analytics_data):
        """
        根据学习进度调整计划
        
        Args:
            current_plan: 当前学习计划
            analytics_data: 分析数据，包含知识点掌握情况
            
        Returns:
            list: 调整后的学习计划
        """
        # 简化版：根据知识点掌握情况，调整后续任务
        # 在实际应用中，可以为掌握度低的知识点增加复习时间
        adjusted_plan = []
        
        # 分析当前掌握情况
        knowledge_point_stats = analytics_data.get("knowledge_point_stats", {})
        weak_points = []
        
        for kp_id, stats in knowledge_point_stats.items():
            if stats.get("total_attempts", 0) > 0:
                correct_rate = stats.get("correct_attempts", 0) / stats.get("total_attempts", 1)
                if correct_rate < 0.6:  # 正确率低于60%的视为弱点
                    weak_points.append(kp_id)
        
        # 调整计划
        for task in current_plan:
            adjusted_task = task.copy()
            
            # 对于未来的任务，如果是复习日，加入弱点复习
            if not task.get("completed", False) and task.get("is_review", False):
                if weak_points and "chapters" in adjusted_task:
                    # 为每个弱点知识点找到对应的章节
                    weak_chapter_tasks = {}
                    for kp_id in weak_points:
                        kp_info = self.content_agent.get_knowledge_point_by_id(kp_id)
                        if kp_info:
                            chapter_id = kp_info["chapter_id"]
                            if chapter_id not in weak_chapter_tasks:
                                chapter_info = self.content_agent.get_chapter_by_id(chapter_id)
                                weak_chapter_tasks[chapter_id] = {
                                    "chapter_id": chapter_id,
                                    "chapter_name": chapter_info["name"] if chapter_info else f"章节{chapter_id}",
                                    "knowledge_points": []
                                }
                            weak_chapter_tasks[chapter_id]["knowledge_points"].append({
                                "id": kp_id,
                                "name": kp_info["name"],
                                "is_weak": True
                            })
                    
                    # 添加到复习任务中
                    if weak_chapter_tasks:
                        adjusted_task["chapters"].extend(list(weak_chapter_tasks.values()))
                        # 增加复习时间
                        adjusted_task["estimated_time_minutes"] += len(weak_points) * 15
            
            adjusted_plan.append(adjusted_task)
        
        return adjusted_plan
    
    def get_today_tasks(self, daily_tasks):
        """
        获取今天的任务
        
        Args:
            daily_tasks: 每日任务列表
            
        Returns:
            dict or None: 今天的任务
        """
        today_str = datetime.now().strftime("%Y-%m-%d")
        for task in daily_tasks:
            if task["date"] == today_str:
                return task
        return None
    
    def get_upcoming_tasks(self, daily_tasks, days=7):
        """
        获取未来几天的任务
        
        Args:
            daily_tasks: 每日任务列表
            days: 天数
            
        Returns:
            list: 未来几天的任务
        """
        today = datetime.now().date()
        upcoming_tasks = []
        
        for task in daily_tasks:
            task_date = datetime.strptime(task["date"], "%Y-%m-%d").date()
            if 0 < (task_date - today).days <= days:
                upcoming_tasks.append(task)
        
        return upcoming_tasks