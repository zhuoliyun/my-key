# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
import json
from pathlib import Path

def calculate_cross_platform_potential(keywords, target_time):
    """简化的跨平台扩展潜力计算（基于微博和推特数据）"""
    try:
        # 1. 获取基础数据
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 微博数据路径
        weibo_path = Path("重点研发") / "data_utils" / "查询结果" / "微博time_seq" / keywords / "hourly_slices" / hour_slice_file
        # 推特数据路径
        twitter_path = Path("重点研发") / "data_utils" / "查询结果" / "推特time_seq" / keywords / "hourly_slices" / hour_slice_file

        # 2. 简化指标计算（使用比例代替标准化）
        # 初始平台影响力（用微博的帖子数量近似）
        weibo_posts = []
        if weibo_path.exists():
            with open(weibo_path, 'r', encoding='utf-8') as f:
                weibo_posts = json.load(f)
        ipi = len(weibo_posts)

        # 跨平台传播速度（用推特/微博帖子数量比近似）
        twitter_posts = []
        if twitter_path.exists():
            with open(twitter_path, 'r', encoding='utf-8') as f:
                twitter_posts = json.load(f)
        cpt = len(twitter_posts) / (len(weibo_posts) + 0.001)  # 避免除零

        # 平台多样性（两平台都存在内容时为1，否则为0）
        pdi = 1 if (len(weibo_posts) > 0 and len(twitter_posts) > 0) else 0

        # 3. 简化的加权计算（固定权重）
        potential = 0.4 * ipi/(ipi+100) + 0.3 * min(cpt, 1) + 0.3 * pdi  # 各项限制在0-1范围

        return round(potential, 4)

    except Exception as e:
        print(f"计算跨平台潜力时出错: {e}")
        return 0.0

def calc_3_1_2(keywords='两会', target_time='2025-03-08 12:00:00'):
    """主分析函数（跨平台扩展潜力计算）"""
    return calculate_cross_platform_potential(keywords, target_time)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_3_1_2(target_time=target_time)
    print(f"在时间切片 {target_time} 的跨平台扩展潜力指数：{result}")
    print("说明：0-1之间的值，越大表示跨平台传播潜力越强")