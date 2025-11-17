import json
from datetime import datetime

def calculate_age_distribution(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算年龄分布"""
    # 年龄分组定义
    AGE_GROUPS = {
        '18岁以下': 0,
        '18-24岁': 0,
        '25-34岁': 0,
        '35-44岁': 0,
        '45-54岁': 0,
        '55-64岁': 0,
        '65岁及以上': 0
    }

    # 转换目标时间格式
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
    hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    
    # 构建小时切片路径（与之前代码保持一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    # if not slice_path.exists():
    #     return {k: "0.00%" for k in AGE_GROUPS}

    # 读取切片数据
    with open(slice_path, 'r', encoding='utf-8') as f:
        hourly_posts = json.load(f)
    
    # 统计年龄分布
    processed_users = set()
    
    for post in hourly_posts:
        user_id = post.get('user_id_str')
        if user_id and user_id not in processed_users:
            processed_users.add(user_id)
            age = post.get('age')
            
            if isinstance(age, (int, float)):
                if age < 18:
                    AGE_GROUPS['18岁以下'] += 1
                elif 18 <= age < 25:
                    AGE_GROUPS['18-24岁'] += 1
                elif 25 <= age < 35:
                    AGE_GROUPS['25-34岁'] += 1
                elif 35 <= age < 45:
                    AGE_GROUPS['35-44岁'] += 1
                elif 45 <= age < 55:
                    AGE_GROUPS['45-54岁'] += 1
                elif 55 <= age < 65:
                    AGE_GROUPS['55-64岁'] += 1
                else:
                    AGE_GROUPS['65岁及以上'] += 1

    # 计算百分比
    total = sum(AGE_GROUPS.values())
    if total > 0:
        return {k: f"{(v/total)*100:.2f}%" for k, v in AGE_GROUPS.items()}
    return {k: "0.00%" for k in AGE_GROUPS}

def calc_1_1_3(keywords='两会', target_time='2025-03-10 10:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（适配新版数据结构）"""
    return calculate_age_distribution(keywords, target_time,TIME_DIR)

if __name__ == '__main__':
    # 示例调用
    result = calc_1_1_3(target_time='2025-03-10 12:00:00')
    print(json.dumps(result, ensure_ascii=False, indent=2))