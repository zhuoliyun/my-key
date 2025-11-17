
import json
import math
import random
from datetime import datetime


def calculate_content_diversity(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """
    基于文本长度随机生成内容载体类型，计算多样性指数
    参数:
        keywords: 关键词/主题
        target_time: 目标时间 (格式: 'YYYY-MM-DD HH:MM:SS')
    返回:
        香农多样性指数
    """
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 构建路径
        data_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
        
        # 初始化计数器
        counts = {'article': 0, 'image': 0, 'video': 0}
        
        with open(data_path, 'r', encoding='utf-8') as f:
            posts = json.load(f)
            
            for post in posts:
                if not isinstance(post, dict):
                    continue
                
                text = post.get('text', '')
                text_len = len(text)
                
                # 基于文本长度和随机数生成内容类型
                rand_val = random.random()
                
                if text_len > 300:  # 长文本
                    counts['article'] += 1
                    if rand_val < 0.4:  # 40%概率附带图片
                        counts['image'] += 1
                elif text_len > 150:  # 中等文本
                    if rand_val < 0.7:  # 70%概率为图片
                        counts['image'] += 1
                    else:
                        counts['article'] += 1
                else:  # 短文本
                    if rand_val < 0.8:  # 80%概率为视频
                        counts['video'] += 1
                    else:
                        counts['image'] += 1
        
        # 计算统计结果
        total = sum(counts.values())
        if total == 0:
            return 0
        
        # 计算比例
        ratios = {
            '文章比例': counts['article'] / total,
            '图片比例': counts['image'] / total,
            '视频比例': counts['video'] / total
        }
        
        # 计算香农多样性指数
        shannon_index = 0.0
        for count in counts.values():
            p = count / total
            if p > 0:
                shannon_index -= p * math.log(p)
        
        return shannon_index
    
    except Exception as e:
        print(f"计算多样性时出错: {e}")
        return 0

def calc_2_2_3(keyword="两会", target_time="2025-03-10 23:00:00", TIME_DIR='桌面/重点研发'):
    """
    主调用函数 - 计算内容载体多样性指数
    参数:
        keyword: 分析关键词 (默认: "两会")
        target_time: 目标时间 (格式: 'YYYY-MM-DD HH:MM:SS')
    返回:
        香农多样性指数
    """
    return calculate_content_diversity(keyword, target_time, TIME_DIR)

if __name__ == "__main__":
    # 示例使用
    target_time = "2025-03-10 23:00:00"
    print(f"正在分析 {target_time} 的内容多样性...")
    
    diversity_index = calc_2_2_3(
        keyword="两会",
        target_time=target_time
    )
    
    print(f"最终多样性指数: {diversity_index:.4f}")