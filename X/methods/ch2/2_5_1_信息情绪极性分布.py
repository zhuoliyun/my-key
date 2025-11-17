
import json
from datetime import datetime

def calculate_emotion_distribution(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """计算情绪极性分布（正面/负面/中性）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 初始化情绪计数器
        emotion_counts = {
            '正面': 0,
            '负面': 0,
            '中立': 0
        }

        # 检查两个平台数据
        for platform in ['推特']:
            path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
                
            with open(path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    if not isinstance(post, dict):
                        continue
                    
                    # 获取情绪标签（兼容不同字段名）
                    emotion = post.get('emotions', '').lower() or post.get('sentiment', '').lower()
                    if 'pos' in emotion or '正面' in emotion:
                        emotion_counts['正面'] += 1
                    elif 'neg' in emotion or '负面' in emotion:
                        emotion_counts['负面'] += 1
                    else:
                        emotion_counts['中立'] += 1

        # 计算比例
        total = sum(emotion_counts.values())
        if total == 0:
            return {'正面': 0.0, '负面': 0.0, '中立': 0.0}
            
        return {
            '正面': round(emotion_counts['正面'] / total, 4),
            '负面': round(emotion_counts['负面'] / total, 4),
            '中立': round(emotion_counts['中立'] / total, 4)
        }

    except Exception as e:
        print(f"计算情绪分布时出错: {e}")
        return {'正面': 0.0, '负面': 0.0, '中立': 0.0}

def calc_2_5_1(keywords='两会', target_time='2024-11-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（情绪极性分布计算）"""
    return calculate_emotion_distribution(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-10 15:00:00"
    result = calc_2_5_1(target_time=target_time)
    print(f"在时间切片 {target_time} 的情绪分布：")
    print(f"正面: {result['正面']:.1%}")
    print(f"负面: {result['负面']:.1%}")
    print(f"中性: {result['中立']:.1%}")