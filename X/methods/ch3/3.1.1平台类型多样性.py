# -*- coding: utf-8 -*-
import math
import json
from pathlib import Path
from datetime import datetime

def load_platform_data(keywords, target_time, platform):
    """加载指定平台的时间切片数据"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 根据平台选择不同的路径
        if platform == '微博':
            slice_path = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices" / hour_slice_file
        else:  # 推特
            slice_path = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices" / hour_slice_file
        
        if not slice_path.exists():
            print(f"警告：{platform}时间切片文件 {hour_slice_file} 不存在")
            return []
            
        with open(slice_path, 'r', encoding='utf-8') as f:
            return json.load(f)
            
    except Exception as e:
        print(f"加载{platform}数据时出错: {e}")
        return []

def calculate_platform_diversity(keywords, target_time):
    """计算推特和微博的平台多样性指数（基于独立时序数据）"""
    # 初始化平台计数器
    platform_counts = {
        '微博': 0,
        '推特': 0
    }

    try:
        # 分别加载两个平台的数据
        weibo_posts = load_platform_data(keywords, target_time, '微博')
        twitter_posts = load_platform_data(keywords, target_time, '推特')
        
        # 统计各平台内容数量
        platform_counts['微博'] = len(weibo_posts)
        platform_counts['推特'] = len(twitter_posts)
        total_content = sum(platform_counts.values())
        
        # 计算香农多样性指数
        diversity_index = 0.0
        if total_content > 0:
            for count in platform_counts.values():
                p = count / total_content
                if p > 0:
                    diversity_index -= p * math.log(p)
        
        return round(diversity_index, 4)

    except Exception as e:
        print(f"计算平台多样性时出错: {e}")
        return 0.0

def calc_3_1_1(keywords='两会', target_time='2025-03-08 12:00:00'):
    """主分析函数（平台多样性计算）"""
    return calculate_platform_diversity(keywords, target_time)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_3_1_1(target_time=target_time)
    print(f"在时间切片 {target_time} 的微博-推特平台多样性指数：{result}")
    print("说明：0.0表示完全集中于一个平台，0.693表示在两个平台完全均匀分布")