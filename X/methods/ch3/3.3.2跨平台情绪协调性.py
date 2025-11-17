# -*- coding: utf-8 -*-
from pathlib import Path
import json
from datetime import datetime

def calculate_emotion_consistency(keywords, target_time):
    """简化的跨平台情绪协调性计算（微博 vs 推特）"""
    try:
        # 初始化情绪统计
        emotions = {
            '微博': {'正面': 0, '负面': 0, '中立': 0},
            '推特': {'正面': 0, '负面': 0, '中立': 0}
        }
        
        # 构建文件路径
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        weibo_path = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices" / hour_slice_file
        twitter_path = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices" / hour_slice_file

        # 统计微博情绪
        if weibo_path.exists():
            with open(weibo_path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    emotion = post.get('emotion', '中立').lower()
                    if '正面' in emotion:
                        emotions['微博']['正面'] += 1
                    elif '负面' in emotion:
                        emotions['微博']['负面'] += 1
                    else:
                        emotions['微博']['中立'] += 1

        # 统计推特情绪
        if twitter_path.exists():
            with open(twitter_path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    emotion = post.get('emotion', '中立').lower()
                    if '正面' in emotion:
                        emotions['推特']['正面'] += 1
                    elif '负面' in emotion:
                        emotions['推特']['负面'] += 1
                    else:
                        emotions['推特']['中立'] += 1

        # 计算情绪比例
        for platform in emotions:
            total = sum(emotions[platform].values())
            if total > 0:
                for emotion in emotions[platform]:
                    emotions[platform][emotion] /= total

        # 简化的协调性计算（比较两个平台的情绪分布差异）
        diff = 0
        for emotion in ['正面', '负面', '中立']:
            diff += abs(emotions['微博'][emotion] - emotions['推特'][emotion])
        
        # 差异越大协调性越低（最大差异2，最小0）
        consistency = 1 - (diff / 2)
        return round(consistency, 2)

    except Exception as e:
        print(f"计算情绪协调性时出错: {e}")
        return 0.5  # 默认中间值

def calc_3_3_2(keywords='两会', target_time='2025-03-08 12:00:00'):
    """主分析函数（情绪协调性计算）"""
    return calculate_emotion_consistency(keywords, target_time)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_3_3_2(target_time=target_time)
    print(f"在时间切片 {target_time} 的跨平台情绪协调性：{result}")
    print("说明：0-1之间的值，1表示完全一致，0表示完全对立")