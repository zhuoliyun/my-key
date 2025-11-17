import json
from datetime import datetime
import numpy as np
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


def calc_2_1_1(keyword="两会", target_time="2025-03-02 00:00:00", TIME_DIR='桌面/重点研发'):
    """
    计算传播速度指数
    :param keyword: 当前关键词
    :param keywords: 关键词列表用于计算全局最小最大值
    :param target_time: 目标时间字符串
    :param weights: 权重字典
    :return: 传播速度指数
    """
    # 帖子路径
    dt = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
    formatted_time = dt.strftime("%Y-%m-%d-%H")
    file_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keyword}/hourly_slices/{formatted_time}.json"
    data = read_json_file(file_path)

    # 初始化帖子数量
    total_retweet_count = 0
    creat_rate = len(data)#帖子的发布速率，代表当天的
    total_post_count = 0
    # 设置默认权重
    
    weights = {
        "post_rate": 0.5,
        "retweet_rate": 0.5
    }
    for post in data:
        created_ts = post["created_hour"]
        if created_ts >= target_time:
            total_post_count += 1
        total_retweet_count += post["retweet_count"]

    CrossPlatformRate = 0
    PostData = np.array([[total_post_count, total_retweet_count, CrossPlatformRate]])  # 1样本×4特征
    # 或者用对数归一化，更平衡
    log_data = np.log1p(PostData)  # log(1+x)避免0值
    log_normalized = log_data / np.max(log_data)
    # print(log_normalized)
    # print(log_normalized)
    # 3. 计算加权热度
    weights = np.array([0.4, 0.5, 0.1])  # 假设参与人数和互动量更重要
    PropagationRate = np.sum(log_normalized * weights)
    result = {
        "原始发布速率(个/h)": total_post_count,
        "原始转发速率(个/h)": total_retweet_count,
        "传播速度指数": PropagationRate
    }
    # print(result)
    return result['传播速度指数']

if __name__ == "__main__":
    print(calc_2_1_1())
