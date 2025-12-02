#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
复习调度代理 (SchedulerAgent)
基于SM-2算法安排下一次复习时间（间隔重复）
"""

from datetime import datetime, timedelta
import json
import os


class SchedulerAgent:
    def __init__(self, data_manager):
        """
        初始化SchedulerAgent
        
        Args:
            data_manager: 数据管理器实例
        """
        self.data_manager = data_manager
        self.review_schedules = {}  # 复习计划缓存
        
        # 加载现有的复习计划
        self._load_review_schedules()
    
    def _load_review_schedules(self):
        """加载复习计划"""
        # 尝试从数据管理器获取复习计划
        schedule_data = self.data_manager._load_json(os.path.join(self.data_manager.data_dir, "review_schedules.json"))
        if schedule_data:
            self.review_schedules = schedule_data
    
    def _save_review_schedules(self):
        """保存复习计划"""
        self.data_manager._save_json(
            os.path.join(self.data_manager.data_dir, "review_schedules.json"),
            self.review_schedules
        )
    
    def update_review_schedule(self, knowledge_point_id, quality_score):
        """
        使用SM-2算法更新知识点的复习计划
        
        Args:
            knowledge_point_id: 知识点ID
            quality_score: 质量分（0-5）
            
        Returns:
            dict: 更新后的复习计划
        """
        # 验证质量分
        if not (0 <= quality_score <= 5):
            raise ValueError("质量分必须在0-5之间")
        
        # 获取当前知识点的复习状态
        if knowledge_point_id not in self.review_schedules:
            # 新知识点，初始化复习状态
            self.review_schedules[knowledge_point_id] = {
                "ef": 2.5,  # 初始记忆强度 (Easiness Factor)
                "repetitions": 0,  # 重复次数
                "interval": 0,  # 复习间隔（天）
                "next_review_date": datetime.now().date().isoformat(),  # 下次复习日期
                "last_review_date": None,  # 最后复习日期
                "history": []  # 复习历史
            }
        
        schedule = self.review_schedules[knowledge_point_id]
        
        # 记录本次复习
        review_record = {
            "timestamp": datetime.now().isoformat(),
            "quality_score": quality_score,
            "previous_ef": schedule["ef"],
            "previous_interval": schedule["interval"]
        }
        schedule["history"].append(review_record)
        
        # 根据SM-2算法更新参数
        if quality_score < 3:
            # 回答质量差，重置复习
            schedule["repetitions"] = 0
            schedule["interval"] = 1
            schedule["ef"] = max(1.3, schedule["ef"] - 0.2)
        else:
            # 更新EF值 (Easiness Factor)
            ef_change = 0.1 - (5 - quality_score) * (0.08 + (5 - quality_score) * 0.02)
            schedule["ef"] = max(1.3, schedule["ef"] + ef_change)
            
            # 更新重复次数和间隔
            schedule["repetitions"] += 1
            
            if schedule["repetitions"] == 1:
                schedule["interval"] = 1  # 第一次复习后间隔1天
            elif schedule["repetitions"] == 2:
                schedule["interval"] = 6  # 第二次复习后间隔6天
            else:
                # 后续根据EF值计算间隔
                schedule["interval"] = round(schedule["interval"] * schedule["ef"])
        
        # 计算下次复习日期
        current_date = datetime.now().date()
        next_review_date = current_date + timedelta(days=schedule["interval"])
        schedule["next_review_date"] = next_review_date.isoformat()
        schedule["last_review_date"] = current_date.isoformat()
        
        # 保存更新后的复习计划
        self._save_review_schedules()
        
        return schedule
    
    def get_due_reviews(self, date=None):
        """
        获取指定日期需要复习的知识点
        
        Args:
            date: 日期字符串 (YYYY-MM-DD)，默认为今天
            
        Returns:
            list: 需要复习的知识点ID列表
        """
        if not date:
            date = datetime.now().date().isoformat()
        
        due_knowledge_points = []
        
        for kp_id, schedule in self.review_schedules.items():
            if schedule["next_review_date"] <= date:
                due_knowledge_points.append({
                    "knowledge_point_id": kp_id,
                    "next_review_date": schedule["next_review_date"],
                    "ef": schedule["ef"],
                    "repetitions": schedule["repetitions"],
                    "interval": schedule["interval"]
                })
        
        # 按优先级排序：EF值低的优先复习（表示记忆难度大）
        due_knowledge_points.sort(key=lambda x: x["ef"])
        
        return due_knowledge_points
    
    def get_future_reviews(self, days=7):
        """
        获取未来几天的复习计划
        
        Args:
            days: 天数
            
        Returns:
            dict: 按日期分组的复习计划
        """
        future_reviews = {}
        today = datetime.now().date()
        
        for day_offset in range(1, days + 1):
            check_date = (today + timedelta(days=day_offset)).isoformat()
            day_reviews = []
            
            for kp_id, schedule in self.review_schedules.items():
                if schedule["next_review_date"] == check_date:
                    day_reviews.append({
                        "knowledge_point_id": kp_id,
                        "ef": schedule["ef"],
                        "repetitions": schedule["repetitions"],
                        "interval": schedule["interval"]
                    })
            
            if day_reviews:
                # 按EF值排序
                day_reviews.sort(key=lambda x: x["ef"])
                future_reviews[check_date] = day_reviews
        
        return future_reviews
    
    def get_review_history(self, knowledge_point_id):
        """
        获取知识点的复习历史
        
        Args:
            knowledge_point_id: 知识点ID
            
        Returns:
            list: 复习历史记录
        """
        if knowledge_point_id in self.review_schedules:
            return self.review_schedules[knowledge_point_id].get("history", [])
        return []
    
    def get_knowledge_point_status(self, knowledge_point_id):
        """
        获取知识点的当前复习状态
        
        Args:
            knowledge_point_id: 知识点ID
            
        Returns:
            dict or None: 复习状态
        """
        if knowledge_point_id in self.review_schedules:
            schedule = self.review_schedules[knowledge_point_id]
            current_date = datetime.now().date().isoformat()
            
            # 计算复习状态
            if schedule["next_review_date"] <= current_date:
                status = "due"  # 需要复习
            elif (datetime.strptime(schedule["next_review_date"], "%Y-%m-%d").date() - 
                  datetime.now().date()).days <= 1:
                status = "soon"  # 即将到期
            else:
                status = "future"  # 未来复习
            
            return {
                "knowledge_point_id": knowledge_point_id,
                "status": status,
                "next_review_date": schedule["next_review_date"],
                "last_review_date": schedule["last_review_date"],
                "repetitions": schedule["repetitions"],
                "ef": schedule["ef"],
                "interval": schedule["interval"]
            }
        return None
    
    def calculate_retention_rate(self, knowledge_point_id):
        """
        估算知识点的记忆保留率
        
        Args:
            knowledge_point_id: 知识点ID
            
        Returns:
            float: 估计的保留率（0-1）
        """
        if knowledge_point_id not in self.review_schedules:
            return 0.0
        
        schedule = self.review_schedules[knowledge_point_id]
        
        # 基于SM-2参数估算保留率
        # 这是一个简化的估算公式
        if schedule["repetitions"] == 0:
            return 0.3  # 初次学习后的估计保留率
        
        # 计算距离上次复习的天数
        if schedule["last_review_date"]:
            days_since_review = (datetime.now().date() - 
                               datetime.strptime(schedule["last_review_date"], "%Y-%m-%d").date()).days
        else:
            days_since_review = 0
        
        # 基于间隔和EF值估算
        # EF值越高，表示难度越低，保留率下降越慢
        # 这里使用一个简化的指数衰减模型
        retention_factor = 0.95  # 基础衰减因子
        retention_rate = retention_factor ** (days_since_review / schedule["ef"])
        
        return min(0.95, max(0.05, retention_rate))  # 限制在合理范围内
    
    def reset_review_schedule(self, knowledge_point_id):
        """
        重置知识点的复习计划
        
        Args:
            knowledge_point_id: 知识点ID
        """
        if knowledge_point_id in self.review_schedules:
            del self.review_schedules[knowledge_point_id]
            self._save_review_schedules()
    
    def batch_update_reviews(self, review_scores):
        """
        批量更新多个知识点的复习计划
        
        Args:
            review_scores: 字典，格式为 {knowledge_point_id: quality_score}
            
        Returns:
            dict: 更新结果
        """
        results = {}
        
        for kp_id, score in review_scores.items():
            try:
                schedule = self.update_review_schedule(kp_id, score)
                results[kp_id] = {
                    "success": True,
                    "next_review_date": schedule["next_review_date"],
                    "message": "复习计划已更新"
                }
            except Exception as e:
                results[kp_id] = {
                    "success": False,
                    "message": str(e)
                }
        
        return results