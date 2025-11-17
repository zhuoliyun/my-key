
import json
from datetime import datetime


def calculate_education_distribution(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算教育程度分布"""
    # 教育程度分类定义
    EDUCATION_DISTRIBUTION = {
        "小学": 0,
        "中学": 0, 
        "大学": 0,
        "研究生": 0,
        "其他": 0
    }

    # 转换目标时间格式
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
    hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    
    # 构建小时切片路径（与之前代码保持一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    # if not slice_path.exists():
    #     return {k: "0.00%" for k in EDUCATION_DISTRIBUTION if k != "其他"}

    # 读取切片数据
    with open(slice_path, 'r', encoding='utf-8') as f:
        hourly_posts = json.load(f)
    
    # 统计教育程度分布
    processed_users = set()
    
    for post in hourly_posts:
        user_id = post.get('user_id_str')
        if user_id and user_id not in processed_users:
            processed_users.add(user_id)
            education = post.get('edu', '').strip()
            
            # 统计教育程度分布
            if education in EDUCATION_DISTRIBUTION:
                EDUCATION_DISTRIBUTION[education] += 1
            else:
                EDUCATION_DISTRIBUTION["其他"] += 1

    # 计算百分比（排除"其他"分类）
    valid_total = sum(v for k, v in EDUCATION_DISTRIBUTION.items() if k != "其他")
    
    if valid_total > 0:
        result = {
            k: f"{(v/valid_total)*100:.2f}%" 
            for k, v in EDUCATION_DISTRIBUTION.items() 
            if k != "其他"
        }
        # 可选：包含其他分类的绝对数量
        # result["其他(数量)"] = str(EDUCATION_DISTRIBUTION["其他"])
    else:
        result = {k: "0.00%" for k in EDUCATION_DISTRIBUTION if k != "其他"}
    
    return result

def calc_1_1_7(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（适配新版数据结构）"""
    return calculate_education_distribution(keywords, target_time, TIME_DIR)

if __name__ == '__main__':
    # 示例调用
    result = calc_1_1_7(target_time='2025-03-08 12:00:00')
    print(json.dumps(result, ensure_ascii=False, indent=2))