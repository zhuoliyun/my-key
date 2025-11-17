import json
from datetime import datetime
# 读取json文件
def read_json_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            # print("JSON 文件内容：", data)
            return data
    except FileNotFoundError:
        print(f"错误：文件 '{file_path}' 不存在！")
    except json.JSONDecodeError:
        print(f"错误：文件 '{file_path}' 不是有效的 JSON 格式！")
    except Exception as e:
        print(f"未知错误：{e}")
def calculate_controversy_index(posts_file, target_time, TIME_DIR='桌面/重点研发'):
    """
    计算争议性指数，并进行归一化
    :param keyword: 当前关键词
    :param keywords: 所有关键词列表，用于计算全局最大最小值
    :param target_time: 目标时间
    :param alpha: 权重系数，用于肯定和否定比例
    :param beta: 权重系数，用于总帖子数
    :return: 归一化后的争议性指数
    """
    # 加载帖子数据
    with open(posts_file, 'r', encoding='utf-8') as f:
        posts_data = json.load(f)

    # 初始化计数
    positive_count = 0  # "肯定"的计数
    negative_count = 0  # "否定"的计数
    total_count = 0  # 总计数

    # 遍历帖子数据
    for post in posts_data:
        created_ts = post.get("created_ts")
        controversy = post.get("emotions")  # 假设“争议性”字段包含“肯定”或“否定”

        # 筛选 target_time 之前的帖子
        if created_ts and created_ts <= target_time and controversy:
            total_count += 1
            if controversy == "肯定":
                positive_count += 1
            elif controversy == "否定":
                negative_count += 1

    # 计算比例
    positive_ratio = positive_count / total_count if total_count > 0 else 0
    negative_ratio = negative_count / total_count if total_count > 0 else 0

    return {
        "肯定比例": positive_ratio,
        "否定比例": negative_ratio,
        "总帖子数": total_count
    }

def calculate_global_min_max(keywords, target_time, alpha=0.5, beta=0.5):
    """
    计算多个关键词的争议性指数最大值和最小值
    :param keywords: 关键词列表
    :param target_time: 目标时间戳
    :param alpha: 权重系数，用于肯定和否定比例
    :param beta: 权重系数，用于总帖子数
    :return: 最大值和最小值字典
    """
    max_index = float('-inf')
    min_index = float('inf')

    for keyword in keywords:
        posts_file = f"X/data/posts/{keyword}_争议性分析.json"
        result = calculate_controversy_index(posts_file, target_time)
        controversy_index = alpha * (1 - abs(result["肯定比例"] - result["否定比例"])) + beta * (
                result["总帖子数"] / (result["总帖子数"] + 1))
        max_index = max(max_index, controversy_index)
        min_index = min(min_index, controversy_index)

    return {"max": max_index, "min": min_index}

def calc_2_1_2(keyword="两会",  target_time="2025-03-15 00:00:00", TIME_DIR='桌面/重点研发',keywords=None, alpha=0.5, beta=0.5):
    """
    计算争议性指数，并进行归一化
    :param keyword: 当前关键词
    :param keywords: 所有关键词列表，用于计算全局最大最小值
    :param target_time: 目标时间
    :param alpha: 权重系数，用于肯定和否定比例
    :param beta: 权重系数，用于总帖子数
    :return: 归一化后的争议性指数
    """
    if keywords is None:
        keywords = ["美国大选"]  # 替换为实际关键词列表
    
    # 1. 读取帖子数据
    dt = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
    formatted_time = dt.strftime("%Y-%m-%d-%H")
    file_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keyword}/hourly_slices/{formatted_time}.json"
    data= read_json_file(file_path)
    
    # 2. 遍历帖子，根据情绪得到肯定&否定
    # 初始化计数
    positive_count = 0  # "肯定"的计数
    negative_count = 0  # "否定"的计数
    total_count = 0  # 总计数

    # 遍历帖子数据
    for post in data:
        controversy = post.get("emotions")  
        if controversy:
            total_count += 1
            if controversy == "正面":
                positive_count += 1
            elif controversy == "负面":
                negative_count += 1
    # 计算比例
    positive_ratio = positive_count / total_count if total_count > 0 else 0
    negative_ratio = negative_count / total_count if total_count > 0 else 0
    # 3. 归一化
    result = {"肯定比例":positive_ratio,"否定比例":negative_ratio,"总帖子数":total_count}
    controversy_index = alpha * (1 - abs(result["肯定比例"] - result["否定比例"])) + beta * (
            result["总帖子数"] / (result["总帖子数"] + 1))

    total_result = {"争议性指数": controversy_index,"肯定比例":positive_ratio,"否定比例":negative_ratio,"总帖子数":total_count}
    return total_result["争议性指数"]

if __name__ == "__main__":
    print(calc_2_1_2())
