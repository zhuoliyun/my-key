# -*- coding: utf-8 -*-
from pathlib import Path
import json
from datetime import datetime

def calculate_emotion_distribution(keywords, target_time):
    """简化的跨平台情感分布计算"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 初始化平台情感统计
        platform_emotions = {
            '微博': {'正面': 0, '负面': 0, '中立': 0},
            '推特': {'正面': 0, '负面': 0, '中立': 0}
        }

        # 微博数据
        weibo_path = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices" / hour_slice_file
        if weibo_path.exists():
            with open(weibo_path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    emotion = post.get('emotion', '中立').lower()
                    if '正面' in emotion:
                        platform_emotions['微博']['正面'] += 1
                    elif '负面' in emotion:
                        platform_emotions['微博']['负面'] += 1
                    else:
                        platform_emotions['微博']['中立'] += 1

        # 推特数据
        twitter_path = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices" / hour_slice_file
        if twitter_path.exists():
            with open(twitter_path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    emotion = post.get('emotion', '中立').lower()
                    if '正面' in emotion:
                        platform_emotions['推特']['正面'] += 1
                    elif '负面' in emotion:
                        platform_emotions['推特']['负面'] += 1
                    else:
                        platform_emotions['推特']['中立'] += 1

        # 计算情感比例
        result = {}
        for platform, counts in platform_emotions.items():
            total = sum(counts.values())
            if total > 0:
                result[platform] = {
                    '正面': round(counts['正面'] / total, 2),
                    '负面': round(counts['负面'] / total, 2),
                    '中立': round(counts['中立'] / total, 2)
                }
            else:
                result[platform] = {'正面': 0.0, '负面': 0.0, '中立': 0.0}

        return result

    except Exception as e:
        print(f"计算情感分布时出错: {e}")
        return {
            '微博': {'正面': 0.0, '负面': 0.0, '中立': 0.0},
            '推特': {'正面': 0.0, '负面': 0.0, '中立': 0.0}
        }

def calc_3_3_3(keywords='两会', target_time='2025-03-08 12:00:00'):
    """主分析函数（情感分布计算）"""
    return calculate_emotion_distribution(keywords, target_time)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_3_3_3(target_time=target_time)
    print("各平台情感分布比例：")
    for platform, dist in result.items():
        print(f"{platform}: 正面 {dist['正面']:.0%} | 负面 {dist['负面']:.0%} | 中性 {dist['中立']:.0%}")