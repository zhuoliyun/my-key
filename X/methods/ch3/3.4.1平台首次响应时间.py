# -*- coding: utf-8 -*-
from pathlib import Path
from datetime import datetime
import json

def calculate_first_response_time(keywords, event_start_time):
    """计算各平台首次响应时间差（简化版）"""
    try:
        event_time = datetime.strptime(event_start_time, '%Y-%m-%d %H:%M:%S')
        result = {'微博': None, '推特': None}
        
        # 检查微博数据
        weibo_dir = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices"
        for file in sorted(weibo_dir.glob('*.json')):
            with open(file, 'r', encoding='utf-8') as f:
                if json.load(f):  # 文件有内容
                    post_time_str = file.stem.replace('-', ' ').replace('_', ':')
                    post_time = datetime.strptime(post_time_str, '%Y-%m-%d %H:%M:%S')
                    delta = (post_time - event_time).total_seconds() / 3600  # 转换为小时
                    result['微博'] = max(0, delta)  # 避免负值
                    break
        
        # 检查推特数据
        twitter_dir = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices"
        for file in sorted(twitter_dir.glob('*.json')):
            with open(file, 'r', encoding='utf-8') as f:
                if json.load(f):  # 文件有内容
                    post_time_str = file.stem.replace('-', ' ').replace('_', ':')
                    post_time = datetime.strptime(post_time_str, '%Y-%m-%d %H:%M:%S')
                    delta = (post_time - event_time).total_seconds() / 3600
                    result['推特'] = max(0, delta)
                    break
        
        return {k: round(v, 2) if v is not None else None for k, v in result.items()}

    except Exception as e:
        print(f"计算响应时间时出错: {e}")
        return {'微博': None, '推特': None}

def calc_3_4_1(keywords='两会', event_start_time='2025-03-08 00:00:00'):
    """主分析函数（首次响应时间计算）"""
    return calculate_first_response_time(keywords, event_start_time)

if __name__ == "__main__":
    event_time = "2025-03-08 00:00:00"
    result = calc_3_4_1(event_start_time=event_time)
    print("各平台首次响应时间差（小时）：")
    for platform, delta in result.items():
        status = f"{delta}小时" if delta is not None else "无响应"
        print(f"{platform}: {status}")