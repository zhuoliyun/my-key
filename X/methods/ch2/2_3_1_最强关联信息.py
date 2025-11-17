
import json
from datetime import datetime

def find_related_keywords(keywords, target_time, related_terms, TIME_DIR='桌面/重点研发'):
    """识别最强关联信息（基于关键词共现统计）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 初始化关键词计数器
        keyword_counts = {term: 0 for term in related_terms}
        total_posts = 0
        
        # 检查两个平台数据
        for platform in ['推特']:
            path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
                
            with open(path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    if not isinstance(post, dict):
                        continue
                    
                    text = post.get('text', '').lower()
                    total_posts += 1
                    
                    # 统计关键词出现次数
                    for term in related_terms:
                        if term.lower() in text:
                            keyword_counts[term] += 1
        
        # 计算关键词关联强度（出现频率）
        result = {}
        for term, count in keyword_counts.items():
            frequency = count / (total_posts + 1)  # 避免除零
            result[term] = round(frequency, 4)
        
        # 按关联强度排序
        sorted_result = dict(sorted(result.items(), key=lambda x: x[1], reverse=True)[:5])
        return sorted_result

    except Exception as e:
        print(f"分析关联信息时出错: {e}")
        return {}

def calc_2_3_1(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（最强关联信息分析）"""
    # 预定义关联关键词列表（可根据具体事件调整）
    related_terms = [
        '经济', '政策', '改革', 
        '民生', '外交', '法律',
        '选举', '提案', '预算'
    ]
    return find_related_keywords(keywords, target_time, related_terms, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_3_1(target_time=target_time)
    print(f"在时间切片 {target_time} 的最强关联信息：")
    for term, freq in result.items():
        print(f"{term}: {freq:.1%} 出现频率")