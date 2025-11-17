# -*- coding: utf-8 -*-
from datetime import datetime
import json
from pathlib import Path

def calculate_hottest_platform(keywords, target_time):
    """简化的最具热度平台计算（微博 vs 推特）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 平台数据路径
        weibo_path = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices" / hour_slice_file
        twitter_path = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices" / hour_slice_file

        # 初始化平台热度数据
        platforms = {
            '微博': {'views': 0, 'engagements': 0, 'posts': 0},
            '推特': {'views': 0, 'engagements': 0, 'posts': 0}
        }

        # 处理微博数据
        if weibo_path.exists():
            with open(weibo_path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    platforms['微博']['views'] += post.get('viewCount', 0)
                    platforms['微博']['engagements'] += post.get('favorite_count', 0) + post.get('reply_count', 0)
                    platforms['微博']['posts'] += 1

        # 处理推特数据
        if twitter_path.exists():
            with open(twitter_path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    platforms['推特']['views'] += post.get('viewCount', 0)
                    platforms['推特']['engagements'] += post.get('favorite_count', 0) + post.get('reply_count', 0)
                    platforms['推特']['posts'] += 1

        # 简化的热度计算（权重：浏览50%，互动30%，发帖20%）
        for platform in platforms:
            platforms[platform]['score'] = (
                0.5 * platforms[platform]['views'] / (platforms[platform]['views'] + 1000) +  # 浏览量归一化
                0.3 * platforms[platform]['engagements'] / (platforms[platform]['engagements'] + 500) +  # 互动量归一化
                0.2 * platforms[platform]['posts'] / (platforms[platform]['posts'] + 100) ) # 发帖量归一化

        # 按热度排序（虽然只有两个平台，但保持接口一致性）
        sorted_platforms = sorted(platforms.items(), key=lambda x: x[1]['score'], reverse=True)
        
        # 返回热度最高的平台（实际只有一个）
        return [platform[0] for platform in sorted_platforms[:1]]  # 只返回第一名

    except Exception as e:
        print(f"计算最具热度平台时出错: {e}")
        return []

def calc_3_2_1(keywords='两会', target_time='2025-03-08 12:00:00'):
    """主分析函数（最具热度平台识别）"""
    return calculate_hottest_platform(keywords, target_time)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_3_2_1(target_time=target_time)
    print(f"在时间切片 {target_time} 的最具热度平台：{result[0] if result else '无数据'}")