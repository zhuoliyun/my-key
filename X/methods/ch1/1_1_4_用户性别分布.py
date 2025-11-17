import json
from datetime import datetime


def calculate_sex_distribution(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算性别分布"""
    # 性别分组定义
    SEX_DISTRIBUTION = {
        '男性': 0,
        '女性': 0,
        '未知': 0  # 添加未知性别分类
    }

    # 转换目标时间格式
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
    hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    
    # 构建小时切片路径（与之前代码保持一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    # if not slice_path.exists():
    #     return {k: "0.00%" for k in SEX_DISTRIBUTION if k != '未知'}

    # 读取切片数据
    with open(slice_path, 'r', encoding='utf-8') as f:
        hourly_posts = json.load(f)
    
    # 统计性别分布
    processed_users = set()
    
    for post in hourly_posts:
        user_id = post.get('user_id_str')
        if user_id and user_id not in processed_users:
            processed_users.add(user_id)
            sex = post.get('sex', '').strip()  # 获取并清理sex字段
            
            if sex == '男性':
                SEX_DISTRIBUTION['男性'] += 1
            elif sex == '女性':
                SEX_DISTRIBUTION['女性'] += 1
            else:
                SEX_DISTRIBUTION['未知'] += 1

    # 计算百分比（排除未知性别）
    valid_total = SEX_DISTRIBUTION['男性'] + SEX_DISTRIBUTION['女性']
    
    if valid_total > 0:
        result = {
            '男性': f"{(SEX_DISTRIBUTION['男性']/valid_total)*100:.2f}%",
            '女性': f"{(SEX_DISTRIBUTION['女性']/valid_total)*100:.2f}%"
        }
    else:
        result = {'男性': "0.00%", '女性': "0.00%"}
    
    # 可选：包含未知性别统计
    # result['未知'] = f"{SEX_DISTRIBUTION['未知']}"
    
    return result

def calc_1_1_4(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（适配新版数据结构）"""
    return calculate_sex_distribution(keywords, target_time,TIME_DIR)

if __name__ == '__main__':
    # 示例调用
    result = calc_1_1_4(target_time='2025-03-08 12:00:00')
    print(json.dumps(result, ensure_ascii=False, indent=2))