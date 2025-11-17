# -*- coding: utf-8 -*-
from pathlib import Path
from datetime import datetime, timedelta
import json

def calculate_platform_interactions(keywords, event_start_time, time_window_hours=24):
    """计算各平台在时间窗口内的互动总量（评论+转发+点赞）"""
    try:
        event_time = datetime.strptime(event_start_time, '%Y-%m-%d %H:%M:%S')
        end_time = event_time + timedelta(hours=time_window_hours)
        
        # 初始化平台互动计数器
        platform_stats = {
            '微博': {
                'comments': 0,
                'reposts': 0,
                'likes': 0,
                'total': 0  # 互动总量
            },
            '推特': {
                'comments': 0,
                'reposts': 0,
                'likes': 0,
                'total': 0
            }
        }

        # 统计微博互动数据
        weibo_dir = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices"
        for file in weibo_dir.glob('*.json'):
            file_time = datetime.strptime(file.stem.replace('-', ' ').replace('_', ':'), '%Y-%m-%d %H:%M:%S')
            if event_time <= file_time <= end_time:
                with open(file, 'r', encoding='utf-8') as f:
                    for post in json.load(f):
                        platform_stats['微博']['comments'] += post.get('reply_count', 0)
                        platform_stats['微博']['reposts'] += post.get('retweet_count', 0)
                        platform_stats['微博']['likes'] += post.get('favorite_count', 0)
        
        # 统计推特互动数据
        twitter_dir = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices"
        for file in twitter_dir.glob('*.json'):
            file_time = datetime.strptime(file.stem.replace('-', ' ').replace('_', ':'), '%Y-%m-%d %H:%M:%S')
            if event_time <= file_time <= end_time:
                with open(file, 'r', encoding='utf-8') as f:
                    for post in json.load(f):
                        platform_stats['推特']['comments'] += post.get('reply_count', 0)
                        platform_stats['推特']['reposts'] += post.get('retweet_count', 0)
                        platform_stats['推特']['likes'] += post.get('favorite_count', 0)
        
        # 计算各平台互动总量
        result = {}
        for platform, stats in platform_stats.items():
            stats['total'] = stats['comments'] + stats['reposts'] + stats['likes']
            result[platform] = {
                'total_interactions': stats['total'],
                'details': {
                    'comments': stats['comments'],
                    'reposts': stats['reposts'],
                    'likes': stats['likes']
                }
            }
        
        return result

    except Exception as e:
        print(f"计算互动数量时出错: {e}")
        return {
            '微博': {'total_interactions': 0, 'details': {'comments': 0, 'reposts': 0, 'likes': 0}},
            '推特': {'total_interactions': 0, 'details': {'comments': 0, 'reposts': 0, 'likes': 0}}
        }

def calc_3_4_3(keywords='两会', event_start_time='2025-03-08 00:00:00'):
    """主分析函数（平台互动数量计算）"""
    return calculate_platform_interactions(keywords, event_start_time)

if __name__ == "__main__":
    event_time = "2025-03-08 00:00:00"
    result = calc_3_4_3(event_start_time=event_time)
    
    print(f"事件发生后24小时内各平台互动数量：")
    for platform, data in result.items():
        print(f"[{platform}]")
        print(f"  总互动量：{data['total_interactions']}")
        print(f"  评论：{data['details']['comments']} | 转发：{data['details']['reposts']} | 点赞：{data['details']['likes']}")