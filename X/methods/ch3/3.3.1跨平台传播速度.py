# -*- coding: utf-8 -*-
from datetime import datetime
from pathlib import Path
import json

def calculate_cross_platform_speed(keywords):
    """最简化的跨平台传播速度计算（微博 vs 推特）"""
    try:
        # 初始化最早出现时间
        first_occurrence = {
            '微博': None,
            '推特': None
        }

        # 检查两个平台的首个切片文件
        base_path = Path("重点研发") / "data_utils" / "查询结果"
        weibo_dir = base_path / "微博time_seq" / keywords / "hourly_slices"
        twitter_dir = base_path / "推特time_seq" / keywords / "hourly_slices"

        # 查找微博最早出现时间
        for weibo_file in sorted(weibo_dir.glob('*.json')):
            with open(weibo_file, 'r', encoding='utf-8') as f:
                if json.load(f):  # 文件有内容
                    timestamp = weibo_file.stem.replace('-', ' ').replace('_', ':')
                    first_occurrence['微博'] = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                    break

        # 查找推特最早出现时间
        for twitter_file in sorted(twitter_dir.glob('*.json')):
            with open(twitter_file, 'r', encoding='utf-8') as f:
                if json.load(f):  # 文件有内容
                    timestamp = twitter_file.stem.replace('-', ' ').replace('_', ':')
                    first_occurrence['推特'] = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                    break

        # 确定初始平台和传播时间差
        if not first_occurrence['微博'] and not first_occurrence['推特']:
            return 0.0
        
        # 简化为：如果两平台都有数据，速度=1；只有单平台，速度=0
        if first_occurrence['微博'] and first_occurrence['推特']:
            return 1.0
        else:
            return 0.0

    except Exception as e:
        print(f"计算传播速度时出错: {e}")
        return 0.0

def calc_3_3_1(keywords='两会'):
    """主分析函数（跨平台传播速度计算）"""
    return calculate_cross_platform_speed(keywords)

if __name__ == "__main__":
    result = calc_3_3_1()
    print(f"跨平台传播速度指数（0-1）：{result}")
    print("说明：1表示快速跨平台传播，0表示单平台传播")