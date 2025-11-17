# -*- coding: utf-8 -*-
from pathlib import Path
from datetime import datetime, timedelta
import json

def calculate_responding_users(keywords, event_start_time, time_window_hours=24):
    """计算各平台在时间窗口内的响应用户数量"""
    try:
        event_time = datetime.strptime(event_start_time, '%Y-%m-%d %H:%M:%S')
        end_time = event_time + timedelta(hours=time_window_hours)
        
        result = {'微博': set(), '推特': set()}  # 使用集合存储用户ID避免重复
        
        # 检查微博数据
        weibo_dir = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices"
        for file in weibo_dir.glob('*.json'):
            # 从文件名解析时间
            file_time_str = file.stem.replace('-', ' ').replace('_', ':')
            file_time = datetime.strptime(file_time_str, '%Y-%m-%d %H:%M:%S')
            
            # 检查是否在时间窗口内
            if event_time <= file_time <= end_time:
                with open(file, 'r', encoding='utf-8') as f:
                    for post in json.load(f):
                        if user_id := post.get('user_id_str'):
                            result['微博'].add(user_id)
        
        # 检查推特数据
        twitter_dir = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices"
        for file in twitter_dir.glob('*.json'):
            file_time_str = file.stem.replace('-', ' ').replace('_', ':')
            file_time = datetime.strptime(file_time_str, '%Y-%m-%d %H:%M:%S')
            
            if event_time <= file_time <= end_time:
                with open(file, 'r', encoding='utf-8') as f:
                    for post in json.load(f):
                        if user_id := post.get('user_id_str'):
                            result['推特'].add(user_id)
        
        return {platform: len(users) for platform, users in result.items()}

    except Exception as e:
        print(f"计算响应用户时出错: {e}")
        return {'微博': 0, '推特': 0}

def calc_3_4_2(keywords='两会', event_start_time='2025-03-08 00:00:00'):
    """主分析函数（响应用户数量计算）"""
    return calculate_responding_users(keywords, event_start_time, time_window_hours=24)

if __name__ == "__main__":
    event_time = "2025-03-08 00:00:00"
    result = calc_3_4_2(event_start_time=event_time)
    print(f"事件发生后24小时内各平台响应用户数量：")
    for platform, count in result.items():
        print(f"{platform}: {count}人")