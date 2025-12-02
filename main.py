#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
考试准备系统主入口
"""

import os
import sys
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.planner_agent import PlannerAgent
from agents.content_agent import ContentAgent
from agents.quiz_agent import QuizAgent
from agents.scheduler_agent import SchedulerAgent
from agents.analytics_agent import AnalyticsAgent
from agents.refine_agent import RefineAgent
from utils.data_manager import DataManager


class ExamPrepSystemUI:
    """
    考试准备系统命令行用户界面
    """
    def __init__(self, planner_agent, content_agent, quiz_agent, scheduler_agent, 
                 analytics_agent, refine_agent, data_manager):
        """
        初始化用户界面
        """
        self.planner_agent = planner_agent
        self.content_agent = content_agent
        self.quiz_agent = quiz_agent
        self.scheduler_agent = scheduler_agent
        self.analytics_agent = analytics_agent
        self.refine_agent = refine_agent
        self.data_manager = data_manager
        
        # 当前测验状态
        self.current_quiz = None
        
        # 欢迎信息
        self.welcome_message = """
        ============================================================
                   欢迎使用考试准备系统
        ============================================================
        系统功能：
        1. 管理学习计划
        2. 进行知识点测验
        3. 查看复习安排
        4. 分析学习效果
        5. 管理错题笔记
        ============================================================
        """
    
    def clear_screen(self):
        """清屏函数"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def pause(self):
        """暂停函数"""
        input("\n按Enter键继续...")
    
    def display_menu(self):
        """显示主菜单"""
        self.clear_screen()
        print(self.welcome_message)
        print("主菜单:")
        print("1. 设置考试信息和生成学习计划")
        print("2. 查看今日学习任务")
        print("3. 开始知识点测验")
        print("4. 查看待复习内容")
        print("5. 查看学习分析报告")
        print("6. 查看错题笔记")
        print("7. 导出学习数据")
        print("0. 退出系统")
        
    def start(self):
        """启动系统"""
        while True:
            self.display_menu()
            choice = input("\n请输入您的选择 (0-7): ").strip()
            
            if choice == "0":
                self.exit_system()
                break
            elif choice == "1":
                self.setup_exam_and_plan()
            elif choice == "2":
                self.view_today_tasks()
            elif choice == "3":
                self.start_quiz()
            elif choice == "4":
                self.view_review_content()
            elif choice == "5":
                self.view_analytics_report()
            elif choice == "6":
                self.view_notes()
            elif choice == "7":
                self.export_data()
            else:
                print("\n无效的选择，请重新输入。")
                self.pause()
    
    def exit_system(self):
        """退出系统"""
        self.clear_screen()
        print("感谢使用考试准备系统！")
        print("祝您学习顺利，考试成功！")
        self.pause()
    
    def setup_exam_and_plan(self):
        """设置考试信息和生成学习计划"""
        self.clear_screen()
        print("设置考试信息和生成学习计划")
        print("=" * 50)
        
        # 获取考试日期
        while True:
            exam_date_str = input("请输入考试日期 (格式: YYYY-MM-DD): ").strip()
            try:
                exam_date = datetime.strptime(exam_date_str, "%Y-%m-%d").date()
                today = datetime.now().date()
                if exam_date <= today:
                    print("考试日期必须在今天之后！")
                    continue
                break
            except ValueError:
                print("日期格式不正确，请重新输入！")
        
        # 获取开始日期
        while True:
            start_date_str = input("请输入开始学习日期 (格式: YYYY-MM-DD，默认为今天): ").strip()
            if not start_date_str:
                start_date = datetime.now().date()
                break
            try:
                start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
                if start_date > exam_date:
                    print("开始日期不能晚于考试日期！")
                    continue
                break
            except ValueError:
                print("日期格式不正确，请重新输入！")
        
        # 生成学习计划
        print("\n正在生成学习计划...")
        try:
            plan = self.planner_agent.generate_study_plan(
                start_date=start_date_str if start_date_str else str(start_date),
                exam_date=exam_date_str
            )
            
            # 显示计划摘要
            days_left = (exam_date - start_date).days
            
            print("\n学习计划生成成功！")
            print(f"考试日期: {exam_date_str}")
            print(f"开始日期: {str(start_date)}")
            print(f"学习天数: {days_left} 天")
            print(f"总知识点数: {sum(len(day['knowledge_points']) for day in plan['daily_tasks'])}")
            print(f"每日平均学习: {sum(len(day['knowledge_points']) for day in plan['daily_tasks']) / days_left:.1f} 个知识点")
            
            # 保存学习计划
            self.data_manager.save_study_plan(plan)
            print("\n学习计划已保存到系统中！")
            
        except Exception as e:
            print(f"生成学习计划失败: {str(e)}")
        
        self.pause()
    
    def view_today_tasks(self):
        """查看今日学习任务"""
        self.clear_screen()
        print("今日学习任务")
        print("=" * 50)
        
        try:
            today_tasks = self.planner_agent.get_today_tasks()
            
            if not today_tasks:
                print("\n您还没有设置学习计划！")
                print("请先在主菜单选择'1. 设置考试信息和生成学习计划'。")
                self.pause()
                return
            
            print(f"\n日期: {today_tasks['date']}")
            print(f"剩余天数: {today_tasks['days_remaining']} 天")
            print(f"\n今日需要学习的知识点 ({len(today_tasks['knowledge_points'])} 个):")
            
            # 按章节分组显示
            by_chapter = {}
            for kp in today_tasks['knowledge_points']:
                chapter_id = kp.get('chapter_id')
                if chapter_id not in by_chapter:
                    chapter = self.content_agent.get_chapter(chapter_id)
                    by_chapter[chapter_id] = {
                        'title': chapter.get('title') if chapter else '未知章节',
                        'points': []
                    }
                by_chapter[chapter_id]['points'].append(kp)
            
            for chapter_id, chapter_info in by_chapter.items():
                print(f"\n◆ {chapter_info['title']}")
                for i, kp in enumerate(chapter_info['points'], 1):
                    print(f"  {i}. {kp.get('title')}")
            
            # 询问用户是否开始学习该任务
            start_study = input("\n是否开始学习今日任务？(y/n): ").lower()
            if start_study == 'y':
                # 记录学习开始
                for kp in today_tasks['knowledge_points']:
                    self.record_study_start(kp['knowledge_point_id'], kp['chapter_id'])
                
                print("\n学习记录已开始！完成后可在测验功能中检验学习效果。")
                
        except Exception as e:
            print(f"获取今日任务失败: {str(e)}")
        
        self.pause()
    
    def record_study_start(self, knowledge_point_id, chapter_id):
        """记录学习开始"""
        study_record = {
            'knowledge_point_id': knowledge_point_id,
            'chapter_id': chapter_id,
            'start_time': datetime.now().isoformat(),
            'end_time': None,
            'duration_minutes': 0,
            'completed': False
        }
        self.data_manager.save_study_record(study_record)
    
    def start_quiz(self):
        """开始知识点测验"""
        self.clear_screen()
        print("知识点测验")
        print("=" * 50)
        
        # 选择测验模式
        print("测验模式:")
        print("1. 按知识点进行测验")
        print("2. 混合知识点测验")
        print("3. 今日任务相关测验")
        print("0. 返回主菜单")
        
        mode_choice = input("\n请选择测验模式 (0-3): ").strip()
        
        if mode_choice == "0":
            return
        elif mode_choice == "1":
            self.quiz_by_knowledge_point()
        elif mode_choice == "2":
            self.quiz_mixed_knowledge_points()
        elif mode_choice == "3":
            self.quiz_today_tasks()
        else:
            print("\n无效的选择！")
            self.pause()
    
    def quiz_by_knowledge_point(self):
        """按知识点进行测验"""
        self.clear_screen()
        print("按知识点进行测验")
        print("=" * 50)
        
        # 显示所有知识点
        knowledge_points = self.content_agent.get_all_knowledge_points()
        
        if not knowledge_points:
            print("\n没有可用的知识点！")
            self.pause()
            return
        
        # 按章节分组显示
        by_chapter = {}
        for kp in knowledge_points:
            chapter_id = kp.get('chapter_id')
            if chapter_id not in by_chapter:
                chapter = self.content_agent.get_chapter(chapter_id)
                by_chapter[chapter_id] = {
                    'title': chapter.get('title') if chapter else '未知章节',
                    'points': []
                }
            by_chapter[chapter_id]['points'].append(kp)
        
        # 显示知识点列表
        kp_list = []
        for chapter_id, chapter_info in by_chapter.items():
            print(f"\n◆ {chapter_info['title']}")
            for i, kp in enumerate(chapter_info['points'], 1):
                kp_list.append(kp)
                print(f"  {i}. {kp.get('title')}")
        
        # 选择知识点
        try:
            kp_index = int(input("\n请选择要测验的知识点编号: ")) - 1
            if 0 <= kp_index < len(kp_list):
                selected_kp = kp_list[kp_index]
                self._conduct_quiz(knowledge_point_id=selected_kp['knowledge_point_id'])
            else:
                print("\n无效的知识点编号！")
                self.pause()
        except ValueError:
            print("\n请输入有效的数字！")
            self.pause()
    
    def quiz_mixed_knowledge_points(self):
        """混合知识点测验"""
        self.clear_screen()
        print("混合知识点测验")
        print("=" * 50)
        
        # 获取题目数量
        while True:
            try:
                num_questions = int(input("请输入要生成的题目数量: "))
                if num_questions <= 0:
                    print("题目数量必须大于0！")
                    continue
                break
            except ValueError:
                print("请输入有效的数字！")
        
        # 生成测验
        self._conduct_quiz(num_questions=num_questions)
    
    def quiz_today_tasks(self):
        """今日任务相关测验"""
        self.clear_screen()
        print("今日任务相关测验")
        print("=" * 50)
        
        # 获取今日任务
        today_tasks = self.planner_agent.get_today_tasks()
        
        if not today_tasks or not today_tasks.get('knowledge_points'):
            print("\n今日没有学习任务或您还没有设置学习计划！")
            self.pause()
            return
        
        # 获取今日知识点ID列表
        knowledge_point_ids = [kp['knowledge_point_id'] for kp in today_tasks['knowledge_points']]
        
        # 获取题目数量
        while True:
            try:
                num_questions = int(input("请输入要生成的题目数量: "))
                if num_questions <= 0:
                    print("题目数量必须大于0！")
                    continue
                break
            except ValueError:
                print("请输入有效的数字！")
        
        # 生成测验
        self._conduct_quiz(knowledge_point_ids=knowledge_point_ids, num_questions=num_questions)
    
    def _conduct_quiz(self, knowledge_point_id=None, knowledge_point_ids=None, num_questions=None):
        """执行测验"""
        try:
            # 生成测验
            if knowledge_point_id:
                self.current_quiz = self.quiz_agent.generate_quiz_by_knowledge_point(
                    knowledge_point_id=knowledge_point_id,
                    num_questions=num_questions
                )
            elif knowledge_point_ids:
                self.current_quiz = self.quiz_agent.generate_mixed_quiz(
                    knowledge_point_ids=knowledge_point_ids,
                    num_questions=num_questions
                )
            else:
                self.current_quiz = self.quiz_agent.generate_mixed_quiz(
                    num_questions=num_questions
                )
            
            if not self.current_quiz or not self.current_quiz.get('questions'):
                print("\n无法生成测验，请检查是否有足够的题目！")
                self.pause()
                return
            
            # 开始测验
            self.current_quiz = self.quiz_agent.start_quiz(self.current_quiz)
            
            # 显示测验信息
            self.clear_screen()
            print("测验开始!")
            print(f"题目数量: {len(self.current_quiz['questions'])}")
            print("=" * 50)
            
            # 答题过程
            for i, question in enumerate(self.current_quiz['questions'], 1):
                self.clear_screen()
                print(f"第 {i} 题 / 共 {len(self.current_quiz['questions'])} 题")
                print("=" * 50)
                print(question['content'])
                
                # 显示选项
                if 'options' in question and question['options']:
                    for key, value in question['options'].items():
                        print(f"{key}. {value}")
                
                # 获取用户答案
                while True:
                    user_answer = input("\n请输入您的答案: ").strip()
                    if user_answer:
                        break
                    print("答案不能为空，请重新输入！")
                
                # 记录答案
                self.current_quiz['answers'][question['question_id']] = user_answer
            
            # 提交测验
            self.clear_screen()
            print("正在评分...")
            result = self.quiz_agent.submit_quiz(self.current_quiz)
            
            # 显示结果
            print("\n测验结果")
            print("=" * 50)
            print(f"总题目数: {result['total_questions']}")
            print(f"答对题目数: {result['correct_answers']}")
            print(f"正确率: {result['accuracy']}%")
            
            # 显示错题信息
            if result['incorrect_questions']:
                print(f"\n答错题目数: {len(result['incorrect_questions'])}")
                print("\n错题详情:")
                
                for i, wrong_q in enumerate(result['incorrect_questions'], 1):
                    print(f"\n{'-' * 40}")
                    print(f"错题 {i}:")
                    print(f"题目: {wrong_q['question']['content']}")
                    print(f"您的答案: {wrong_q['user_answer']}")
                    print(f"正确答案: {wrong_q['correct_answer']}")
                    if 'explanation' in wrong_q:
                        print(f"解释: {wrong_q['explanation']}")
                
                # 询问是否创建错题笔记
                create_notes = input("\n是否为错题创建复习笔记？(y/n): ").lower()
                if create_notes == 'y':
                    for wrong_q in result['incorrect_questions']:
                        note = self.refine_agent.create_review_note(
                            question_id=wrong_q['question']['question_id'],
                            user_answer=wrong_q['user_answer'],
                            correct_answer=wrong_q['correct_answer'],
                            explanation=wrong_q.get('explanation')
                        )
                    print("\n错题笔记已创建成功！")
            
            # 显示知识点掌握情况
            print("\n知识点掌握情况:")
            for kp_id, mastery in result['knowledge_point_mastery'].items():
                kp = self.content_agent.get_knowledge_point(kp_id)
                kp_title = kp.get('title') if kp else f"知识点 {kp_id}"
                print(f"- {kp_title}: {mastery['level']} (正确率: {mastery['accuracy']}%)")
            
            # 更新复习计划
            print("\n系统已自动更新复习计划！")
            
        except Exception as e:
            print(f"\n测验过程中发生错误: {str(e)}")
        
        self.pause()
    
    def view_review_content(self):
        """查看待复习内容"""
        self.clear_screen()
        print("待复习内容")
        print("=" * 50)
        
        try:
            # 获取待复习的知识点
            due_items = self.scheduler_agent.get_due_for_review()
            
            if not due_items:
                print("\n今天没有需要复习的内容！")
                self.pause()
                return
            
            print(f"\n今天需要复习的知识点数量: {len(due_items)}")
            
            # 按章节分组显示
            by_chapter = {}
            for item in due_items:
                kp_id = item['knowledge_point_id']
                kp = self.content_agent.get_knowledge_point(kp_id)
                if kp:
                    chapter_id = kp.get('chapter_id')
                    if chapter_id not in by_chapter:
                        chapter = self.content_agent.get_chapter(chapter_id)
                        by_chapter[chapter_id] = {
                            'title': chapter.get('title') if chapter else '未知章节',
                            'items': []
                        }
                    by_chapter[chapter_id]['items'].append({
                        'knowledge_point': kp,
                        'review_data': item
                    })
            
            # 显示待复习内容
            for chapter_id, chapter_info in by_chapter.items():
                print(f"\n◆ {chapter_info['title']} ({len(chapter_info['items'])} 个知识点)")
                for i, item in enumerate(chapter_info['items'], 1):
                    kp = item['knowledge_point']
                    review_data = item['review_data']
                    print(f"  {i}. {kp.get('title')}")
                    print(f"     - 复习次数: {review_data.get('repetitions', 0)}")
                    print(f"     - 上次复习: {review_data.get('last_review_time')}")
            
            # 询问是否开始复习
            start_review = input("\n是否开始复习这些内容？(y/n): ").lower()
            if start_review == 'y':
                # 获取待复习知识点的ID列表
                kp_ids = [item['knowledge_point_id'] for item in due_items]
                # 生成复习测验
                self._conduct_quiz(knowledge_point_ids=kp_ids)
        
        except Exception as e:
            print(f"\n获取待复习内容失败: {str(e)}")
        
        self.pause()
    
    def view_analytics_report(self):
        """查看学习分析报告"""
        self.clear_screen()
        print("学习分析报告")
        print("=" * 50)
        
        print("报告选项:")
        print("1. 查看总体学习报告")
        print("2. 查看指定时间段报告")
        print("3. 查看知识点掌握程度")
        print("4. 查看学习时间分析")
        print("0. 返回主菜单")
        
        choice = input("\n请选择报告类型 (0-4): ").strip()
        
        if choice == "0":
            return
        elif choice == "1":
            report = self.analytics_agent.generate_performance_report()
            self._display_performance_report(report)
        elif choice == "2":
            start_date = input("请输入开始日期 (YYYY-MM-DD): ").strip()
            end_date = input("请输入结束日期 (YYYY-MM-DD): ").strip()
            try:
                report = self.analytics_agent.generate_performance_report(start_date, end_date)
                self._display_performance_report(report)
            except ValueError as e:
                print(f"\n日期格式错误: {str(e)}")
                self.pause()
        elif choice == "3":
            self._display_knowledge_point_mastery()
        elif choice == "4":
            time_analysis = self.analytics_agent.generate_study_time_analysis()
            self._display_time_analysis(time_analysis)
        else:
            print("\n无效的选择！")
            self.pause()
    
    def _display_performance_report(self, report):
        """显示表现报告"""
        self.clear_screen()
        print("学习表现报告")
        print("=" * 50)
        
        # 报告时间段
        period = report['report_period']
        print(f"报告时间段: {period['start_date']} 至 {period['end_date']}")
        print()
        
        # 摘要信息
        summary = report['summary']
        print("总体表现摘要:")
        print(f"- 总答题次数: {summary['total_attempts']}")
        print(f"- 答对次数: {summary['correct_attempts']}")
        print(f"- 总体正确率: {summary['overall_accuracy']}%")
        print(f"- 平均质量分: {summary['average_quality_score']}/5")
        print(f"- 评价: {summary['evaluation']}")
        print()
        
        # 知识点分析
        kp_analysis = report['knowledge_point_analysis']
        print(f"知识点分析 (共 {kp_analysis['total_knowledge_points']} 个知识点)")
        
        # 薄弱知识点
        if kp_analysis['weak_points']:
            print("\n薄弱知识点:")
            for i, wp in enumerate(kp_analysis['weak_points'], 1):
                kp = self.content_agent.get_knowledge_point(wp['knowledge_point_id'])
                kp_title = kp.get('title') if kp else f"知识点 {wp['knowledge_point_id']}"
                print(f"  {i}. {kp_title}: 正确率 {wp['accuracy']}% ({wp['attempts']}次尝试)")
        
        # 强项知识点
        if kp_analysis['strong_points']:
            print("\n表现优秀的知识点:")
            for i, sp in enumerate(kp_analysis['strong_points'], 1):
                kp = self.content_agent.get_knowledge_point(sp['knowledge_point_id'])
                kp_title = kp.get('title') if kp else f"知识点 {sp['knowledge_point_id']}"
                print(f"  {i}. {kp_title}: 正确率 {sp['accuracy']}% ({sp['attempts']}次尝试)")
        print()
        
        # 建议
        print("学习建议:")
        for i, rec in enumerate(report['recommendations'], 1):
            print(f"  {i}. {rec}")
        
        self.pause()
    
    def _display_knowledge_point_mastery(self):
        """显示知识点掌握程度"""
        self.clear_screen()
        print("知识点掌握程度")
        print("=" * 50)
        
        # 获取所有知识点
        knowledge_points = self.content_agent.get_all_knowledge_points()
        
        if not knowledge_points:
            print("\n没有可用的知识点！")
            self.pause()
            return
        
        # 按章节分组显示
        by_chapter = {}
        for kp in knowledge_points:
            chapter_id = kp.get('chapter_id')
            if chapter_id not in by_chapter:
                chapter = self.content_agent.get_chapter(chapter_id)
                by_chapter[chapter_id] = {
                    'title': chapter.get('title') if chapter else '未知章节',
                    'points': []
                }
            by_chapter[chapter_id]['points'].append(kp)
        
        # 显示掌握程度
        for chapter_id, chapter_info in by_chapter.items():
            print(f"\n◆ {chapter_info['title']}")
            for kp in chapter_info['points']:
                mastery = self.analytics_agent.get_knowledge_point_mastery_level(kp['knowledge_point_id'])
                print(f"  - {kp.get('title')}: {mastery['mastery_level']} (得分: {mastery['mastery_score']})")
        
        self.pause()
    
    def _display_time_analysis(self, time_analysis):
        """显示学习时间分析"""
        self.clear_screen()
        print("学习时间分析")
        print("=" * 50)
        
        print(f"总学习时间: {time_analysis['total_study_time_minutes']} 分钟")
        print(f"平均每日学习时间: {time_analysis['average_daily_time_minutes']} 分钟")
        
        if time_analysis['daily_study_time']:
            print("\n每日学习时间:")
            sorted_days = sorted(time_analysis['daily_study_time'].items())
            for date, minutes in sorted_days[-7:]:  # 显示最近7天
                hours = minutes // 60
                mins = minutes % 60
                if hours > 0:
                    print(f"  {date}: {hours}小时{mins}分钟")
                else:
                    print(f"  {date}: {mins}分钟")
        
        self.pause()
    
    def view_notes(self):
        """查看错题笔记"""
        self.clear_screen()
        print("错题笔记")
        print("=" * 50)
        
        print("笔记选项:")
        print("1. 查看所有笔记")
        print("2. 查看重要笔记")
        print("3. 查看待复习笔记")
        print("0. 返回主菜单")
        
        choice = input("\n请选择 (0-3): ").strip()
        
        if choice == "0":
            return
        elif choice == "1":
            notes = self.data_manager.get_all_review_notes()
        elif choice == "2":
            notes = self.refine_agent.get_important_notes()
        elif choice == "3":
            notes = self.refine_agent.get_notes_due_for_review()
        else:
            print("\n无效的选择！")
            self.pause()
            return
        
        if not notes:
            print("\n没有找到相关笔记！")
            self.pause()
            return
        
        print(f"\n找到 {len(notes)} 篇笔记")
        
        # 显示笔记列表
        for i, note in enumerate(notes, 1):
            kp = self.content_agent.get_knowledge_point(note.get('knowledge_point_id'))
            kp_title = kp.get('title') if kp else "未知知识点"
            
            print(f"\n{i}. {kp_title}")
            print(f"   创建时间: {note.get('creation_time')}")
            print(f"   复习次数: {note.get('review_count', 0)}")
            print(f"   重要性: {'★' * note.get('importance', 3)}")
        
        # 选择查看笔记内容
        try:
            note_index = int(input("\n请输入要查看的笔记编号 (0 返回): ")) - 1
            if 0 <= note_index < len(notes):
                selected_note = notes[note_index]
                self._display_note_content(selected_note)
            elif note_index == -1:
                return
            else:
                print("\n无效的笔记编号！")
                self.pause()
        except ValueError:
            print("\n请输入有效的数字！")
            self.pause()
    
    def _display_note_content(self, note):
        """显示笔记内容"""
        self.clear_screen()
        print("笔记详情")
        print("=" * 50)
        
        print(note['content'])
        
        # 询问是否标记为已复习
        mark_reviewed = input("\n是否标记此笔记为已复习？(y/n): ").lower()
        if mark_reviewed == 'y':
            success = self.refine_agent.mark_note_as_reviewed(note['note_id'])
            if success:
                print("\n笔记已标记为已复习！")
            else:
                print("\n标记失败！")
        
        self.pause()
    
    def export_data(self):
        """导出学习数据"""
        self.clear_screen()
        print("导出学习数据")
        print("=" * 50)
        
        try:
            file_path = self.analytics_agent.export_analytics_data()
            print(f"\n数据导出成功！")
            print(f"导出文件路径: {file_path}")
        except Exception as e:
            print(f"\n数据导出失败: {str(e)}")
        
        self.pause()


def main():
    """主函数"""
    try:
        print("欢迎使用考试准备系统")
        
        # 初始化数据管理器
        data_manager = DataManager()
        
        # 初始化各个代理
        content_agent = ContentAgent(data_manager)
        planner_agent = PlannerAgent(content_agent)
        quiz_agent = QuizAgent(content_agent)
        scheduler_agent = SchedulerAgent(data_manager)
        analytics_agent = AnalyticsAgent(data_manager)
        refine_agent = RefineAgent(data_manager, content_agent)  # 修正RefineAgent的参数
        
        # 初始化用户界面
        ui = ExamPrepSystemUI(
            planner_agent=planner_agent,
            content_agent=content_agent,
            quiz_agent=quiz_agent,
            scheduler_agent=scheduler_agent,
            analytics_agent=analytics_agent,
            refine_agent=refine_agent,
            data_manager=data_manager
        )
        
        # 启动用户界面
        ui.start()
    except KeyboardInterrupt:
        print("\n\n程序已被用户中断")
    except Exception as e:
        print(f"\n系统运行出错: {str(e)}")
        import traceback
        traceback.print_exc()
        input("\n按Enter键退出...")
    finally:
        print("\n考试准备系统已关闭")


if __name__ == "__main__":
    main()