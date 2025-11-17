# -*- coding: utf-8 -*-
from pathlib import Path
import json
from datetime import datetime

def calculate_controversy_distribution(keywords, target_time):
    """简化的跨平台争议性分布计算"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 初始化平台情感统计
        platform_stats = {
            '微博': {'正面': 0, '负面': 0},
            '推特': {'正面': 0, '负面': 0}
        }

        # 微博数据
        weibo_path = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices" / hour_slice_file
        if weibo_path.exists():
            with open(weibo_path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    emotion = post.get('emotion', '').lower()
                    if '正面' in emotion:
                        platform_stats['微博']['正面'] += 1
                    elif '负面' in emotion:
                        platform_stats['微博']['负面'] += 1

        # 推特数据
        twitter_path = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices" / hour_slice_file
        if twitter_path.exists():
            with open(twitter_path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    emotion = post.get('emotion', '').lower()
                    if '正面' in emotion:
                        platform_stats['推特']['正面'] += 1
                    elif '负面' in emotion:
                        platform_stats['推特']['负面'] += 1

        # 计算争议性指数（1 - |正面比例 - 负面比例|）
        result = {}
        for platform, stats in platform_stats.items():
            total = stats['正面'] + stats['负面']
            if total > 0:
                pos_ratio = stats['正面'] / total
                neg_ratio = stats['负面'] / total
                controversy = 1 - abs(pos_ratio - neg_ratio)  # 值越大争议性越高
            else:
                controversy = 0.0
            result[platform] = round(controversy, 2)
        
        return result

    except Exception as e:
        print(f"计算争议性分布时出错: {e}")
        return {'微博': 0.0, '推特': 0.0}

def calc_3_3_4(keywords='两会', target_time='2025-03-08 12:00:00'):
    """主分析函数（争议性分布计算）"""
    return calculate_controversy_distribution(keywords, target_time)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_3_3_4(target_time=target_time)
    print("各平台争议性指数（0-1，值越大争议性越高）：")
    for platform, score in result.items():
        print(f"{platform}: {score:.2f}")